/*
 * HaLow broadcast link test.
 *
 * The sender transmits numbered UDP multicast packets in bursts, one burst per
 * video frame. The receiver counts what arrives, and works out how many blocks
 * could be rebuilt if n - k of every n packets were repair data. No repair data
 * is actually generated, only counted.
 *
 * The receiver answers the last packet it gets of each video frame. The sender
 * times that round trip with its own clock, so the two clocks need no syncing.
 */
#define _GNU_SOURCE
#include <arpa/inet.h>
#include <errno.h>
#include <getopt.h>
#include <net/if.h>
#include <netinet/in.h>
#include <poll.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <time.h>
#include <unistd.h>

#define MAGIC 0x484c5431u /* "HLT1" */
#define MAX_SIZE 2200
#define MAX_N 64
#define MAX_RTT 200000
#define WINDOW 32 /* blocks held open for late packets */

struct packet {
	uint32_t magic;
	uint32_t run;
	uint32_t seq;
	uint32_t last_in_frame;
	uint64_t sent_us; /* sender's clock, returned untouched */
	uint32_t n;
	uint32_t k;
} __attribute__((packed));

struct options {
	const char *group;
	const char *ifname;
	int port;
	int kbps;
	int size;
	int fps;
	int n;
	int k;
	int seconds;
};

static volatile sig_atomic_t stop;

static void on_signal(int sig)
{
	(void)sig;
	stop = 1;
}

static uint64_t now_us(void)
{
	struct timespec ts;

	clock_gettime(CLOCK_MONOTONIC, &ts);
	return (uint64_t)ts.tv_sec * 1000000u + ts.tv_nsec / 1000;
}

static void die(const char *what)
{
	perror(what);
	exit(1);
}

static int cmp_u32(const void *a, const void *b)
{
	uint32_t x = *(const uint32_t *)a, y = *(const uint32_t *)b;

	return (x > y) - (x < y);
}

static int open_socket(void)
{
	int fd = socket(AF_INET, SOCK_DGRAM, 0);
	int buf = 1 << 20;

	if (fd < 0)
		die("socket");
	setsockopt(fd, SOL_SOCKET, SO_RCVBUF, &buf, sizeof(buf));
	return fd;
}

static int run_send(const struct options *o)
{
	static uint32_t rtt[MAX_RTT];
	static uint8_t buf[MAX_SIZE];
	struct packet *p = (struct packet *)buf;
	struct sockaddr_in to = { .sin_family = AF_INET, .sin_port = htons(o->port) };
	struct ip_mreqn mreq = { .imr_ifindex = if_nametoindex(o->ifname) };
	double per_frame = o->kbps * 1000.0 / 8.0 / o->size / o->fps;
	uint64_t start, end, next_frame;
	uint32_t seq = 0, frames = 0, nrtt = 0, send_errors = 0;
	double owed = 0;
	int fd = open_socket();

	if (!mreq.imr_ifindex)
		die(o->ifname);
	if (setsockopt(fd, IPPROTO_IP, IP_MULTICAST_IF, &mreq, sizeof(mreq)))
		die("IP_MULTICAST_IF");
	if (inet_pton(AF_INET, o->group, &to.sin_addr) != 1)
		die("group address");

	p->magic = htonl(MAGIC);
	p->run = htonl((uint32_t)now_us() ^ ((uint32_t)getpid() << 16));
	p->n = htonl(o->n);
	p->k = htonl(o->k);

	printf("Sending %d kb/s to %s on %s: %d frames/s, %.1f packets/frame of %d bytes\n",
	       o->kbps, o->group, o->ifname, o->fps, per_frame, o->size);

	start = next_frame = now_us();
	end = start + (uint64_t)o->seconds * 1000000u;
	while (!stop) {
		uint64_t now = now_us();

		if (now >= next_frame && now < end) {
			int count;

			owed += per_frame;
			count = (int)owed;
			owed -= count;
			for (int i = 0; i < count; i++) {
				uint64_t t = now_us();

				p->seq = htonl(seq++);
				p->last_in_frame = htonl(i == count - 1);
				/* Every packet carries the time its frame began. */
				memcpy(&p->sent_us, i ? &now : &t, sizeof(t));
				if (!i)
					now = t;
				if (sendto(fd, buf, o->size, 0, (struct sockaddr *)&to,
					   sizeof(to)) < 0)
					send_errors++;
			}
			frames++;
			next_frame = start + (uint64_t)frames * 1000000u / o->fps;
			continue;
		}
		if (now >= end + 1000000u)
			break;

		struct pollfd pfd = { .fd = fd, .events = POLLIN };
		uint64_t wake = now < end ? next_frame : end + 1000000u;
		int wait_ms = wake > now ? (int)((wake - now) / 1000) : 0;

		if (poll(&pfd, 1, wait_ms) > 0) {
			struct packet reply;
			uint64_t t;

			if (recv(fd, &reply, sizeof(reply), 0) == sizeof(reply) &&
			    reply.magic == htonl(MAGIC) && reply.run == p->run &&
			    nrtt < MAX_RTT) {
				memcpy(&t, &reply.sent_us, sizeof(t));
				rtt[nrtt++] = (uint32_t)(now_us() - t);
			}
		}
	}

	printf("Sent %u packets in %u frames, %u send errors\n", seq, frames, send_errors);
	if (!nrtt) {
		printf("No replies came back\n");
		return 1;
	}
	qsort(rtt, nrtt, sizeof(rtt[0]), cmp_u32);
	printf("Frame start to reply: median %.1f ms, 95%% %.1f ms, worst %.1f ms (%u of %u frames answered)\n",
	       rtt[nrtt / 2] / 1000.0, rtt[(uint64_t)nrtt * 95 / 100] / 1000.0,
	       rtt[nrtt - 1] / 1000.0, nrtt, frames);
	return 0;
}

/* Receiver totals. "sec" is since the last printed line, "all" is the whole run. */
struct tally {
	uint32_t got, lost, blocks, broken;
	uint32_t longest_gap_ms;
};

static struct tally sec, all;
static uint8_t have[WINDOW][MAX_N];
static uint32_t base_block; /* oldest block still open */
static uint32_t top_seq;    /* highest packet number seen */

static void close_block(int n, int k)
{
	uint8_t *row = have[base_block % WINDOW];
	uint32_t got = 0;

	for (int i = 0; i < n; i++)
		got += row[i];
	sec.got += got;
	sec.lost += n - got;
	sec.blocks++;
	sec.broken += got < (uint32_t)k;
	memset(row, 0, MAX_N);
	base_block++;
}

static void print_tally(const char *label, const struct tally *t)
{
	uint32_t total = t->got + t->lost;

	printf("%s: %u packets, %.2f%% lost, %u of %u blocks could not be rebuilt, longest gap %u ms\n",
	       label, t->got, total ? 100.0 * t->lost / total : 0.0, t->broken, t->blocks,
	       t->longest_gap_ms);
	fflush(stdout);
}

static void fold_second(void)
{
	all.got += sec.got;
	all.lost += sec.lost;
	all.blocks += sec.blocks;
	all.broken += sec.broken;
	if (sec.longest_gap_ms > all.longest_gap_ms)
		all.longest_gap_ms = sec.longest_gap_ms;
	memset(&sec, 0, sizeof(sec));
}

/* Count the blocks still open. The last one may be partial, so leave it out. */
static void finish_run(int n, int k)
{
	while (base_block < (top_seq + 1) / n)
		close_block(n, k);
	fold_second();
	print_tally("TOTAL", &all);
}

static int run_recv(const struct options *o)
{
	static uint8_t buf[MAX_SIZE + 1];
	struct sockaddr_in at = { .sin_family = AF_INET, .sin_port = htons(o->port) };
	struct ip_mreqn mreq = { .imr_ifindex = if_nametoindex(o->ifname) };
	uint32_t run = 0;
	uint64_t last_rx = 0, next_print = 0;
	int n = 0, k = 0, active = 0, one = 1;
	int fd = open_socket();

	if (!mreq.imr_ifindex)
		die(o->ifname);
	setsockopt(fd, SOL_SOCKET, SO_REUSEADDR, &one, sizeof(one));
	if (bind(fd, (struct sockaddr *)&at, sizeof(at)))
		die("bind");
	if (inet_pton(AF_INET, o->group, &mreq.imr_multiaddr) != 1)
		die("group address");
	if (setsockopt(fd, IPPROTO_IP, IP_ADD_MEMBERSHIP, &mreq, sizeof(mreq)))
		die("IP_ADD_MEMBERSHIP");
	printf("Listening for %s on %s. Stop with Ctrl-C.\n", o->group, o->ifname);
	fflush(stdout);

	while (!stop) {
		struct pollfd pfd = { .fd = fd, .events = POLLIN };
		struct sockaddr_in from;
		socklen_t from_len = sizeof(from);
		struct packet *p = (struct packet *)buf;
		uint32_t seq, block;
		uint64_t now;
		ssize_t len;

		int ready = poll(&pfd, 1, 200);

		now = now_us();
		if (active && now >= next_print) {
			if (now - last_rx > 2000000u) {
				/* The run ended. Trailing losses cannot be seen. */
				finish_run(n, k);
				active = 0;
			} else {
				print_tally("1 s", &sec);
				fold_second();
				next_print += 1000000u;
			}
		}
		if (ready <= 0)
			continue;

		len = recvfrom(fd, buf, sizeof(buf), 0, (struct sockaddr *)&from, &from_len);
		if (len < (ssize_t)sizeof(*p) || p->magic != htonl(MAGIC))
			continue;
		seq = ntohl(p->seq);

		if (!active || p->run != run) {
			if (ntohl(p->n) < 1 || ntohl(p->n) > MAX_N || ntohl(p->k) < 1 ||
			    ntohl(p->k) > ntohl(p->n))
				continue;
			if (active) {
				finish_run(n, k);
			} else if (p->run == run && run) {
				continue; /* straggler from a finished run */
			}
			run = p->run;
			n = ntohl(p->n);
			k = ntohl(p->k);
			memset(have, 0, sizeof(have));
			memset(&sec, 0, sizeof(sec));
			memset(&all, 0, sizeof(all));
			base_block = seq / n + (seq % n != 0); /* skip a partial first block */
			top_seq = seq;
			next_print = now + 1000000u;
			last_rx = now;
			active = 1;
			printf("New run: any %d of %d packets rebuild a block\n", k, n);
		}

		if ((now - last_rx) / 1000 > sec.longest_gap_ms)
			sec.longest_gap_ms = (now - last_rx) / 1000;
		last_rx = now;
		if (seq > top_seq)
			top_seq = seq;

		block = seq / n;
		if (block >= base_block) {
			while (block - base_block >= WINDOW)
				close_block(n, k);
			have[block % WINDOW][seq % n] = 1;
		}
		if (ntohl(p->last_in_frame))
			sendto(fd, p, sizeof(*p), 0, (struct sockaddr *)&from, from_len);
	}
	if (active)
		finish_run(n, k);
	return 0;
}

static void usage(void)
{
	fprintf(stderr,
		"halow_linktest send -i <interface> [options]\n"
		"halow_linktest recv -i <interface> [-g group] [-p port]\n"
		"  -g group address      (224.0.0.200)\n"
		"  -p port               (5600)\n"
		"  -r total kb/s, repair data included (6000)\n"
		"  -s bytes per packet   (1400)\n"
		"  -f video frames/s     (60)\n"
		"  -n packets per block  (12)\n"
		"  -k packets needed to rebuild a block (8)\n"
		"  -t seconds            (60)\n");
	exit(2);
}

int main(int argc, char **argv)
{
	/* 224.0.0.x is never filtered or turned into unicast by a Linux bridge. */
	struct options o = { "224.0.0.200", NULL, 5600, 6000, 1400, 60, 12, 8, 60 };
	int c;

	if (argc < 2)
		usage();
	while ((c = getopt(argc - 1, argv + 1, "g:i:p:r:s:f:n:k:t:")) != -1) {
		switch (c) {
		case 'g': o.group = optarg; break;
		case 'i': o.ifname = optarg; break;
		case 'p': o.port = atoi(optarg); break;
		case 'r': o.kbps = atoi(optarg); break;
		case 's': o.size = atoi(optarg); break;
		case 'f': o.fps = atoi(optarg); break;
		case 'n': o.n = atoi(optarg); break;
		case 'k': o.k = atoi(optarg); break;
		case 't': o.seconds = atoi(optarg); break;
		default: usage();
		}
	}
	if (!o.ifname || o.port < 1 || o.kbps < 1 || o.fps < 1 || o.seconds < 1 ||
	    o.size < (int)sizeof(struct packet) || o.size > MAX_SIZE || o.n < 1 || o.n > MAX_N ||
	    o.k < 1 || o.k > o.n)
		usage();

	/* No SA_RESTART, so Ctrl-C interrupts poll(). */
	struct sigaction sa = { .sa_handler = on_signal };

	sigaction(SIGINT, &sa, NULL);
	sigaction(SIGTERM, &sa, NULL);

	if (!strcmp(argv[1], "send"))
		return run_send(&o);
	if (!strcmp(argv[1], "recv"))
		return run_recv(&o);
	usage();
}
