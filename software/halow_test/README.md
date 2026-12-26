# HaLow broadcast test

Tests whether Wi-Fi HaLow can carry the goggles video as broadcasts that nobody acknowledges. It needs two Morse Micro HaLowLink 2 units and a computer. Nothing here has run on real radios yet.

What has been checked: the driver and test program compile for the HaLowLink 2, the full firmware image builds, the setup script writes and undoes the right settings on that image's software, and the loss count is right on a computer.

**Part 1 uses the stock firmware.** Part 2 uses the patched driver and removes the need to join a network first. Do Part 2 only if Part 1 passes.

| File | What it is |
|---|---|
| `halow_test_setup.sh` | Sets up each unit for the test, and undoes it |
| `openwrt/halow-linktest` | The test program, sender and receiver in one |
| `openwrt/driver-patch` | The driver change: one setting, `fixed_mcast_mcs` |
| `build.sh` | Builds the test program and the patched firmware |

## Pass marks

At 500 m with clear line of sight, sending 6 Mb/s for 60 seconds:

| Measure | Pass |
|---|---|
| Packets lost | Under 5% |
| Blocks that could not be rebuilt | Under 0.1% |
| Frame start to reply, median | Under 25 ms |
| Longest gap | Under 100 ms |

The 6 Mb/s is 4 Mb/s of video plus repair data: any 8 of every 12 packets rebuild a block. The delay includes the reply's trip back, so the one-way delay is a little less.

## Before you start

1. Fit the antenna on each unit before you power it.
2. Update both units to release 3.4.0 on the Upgrade page. The patch and program are built from the matching source branch, `3.4-dev`.
3. Turn on SSH on each unit: Advanced Config, Administration, SSH Access. The login is on the label.
4. Both units use the address 192.168.12.1, so connect your computer to one at a time.
5. Copy the two files to each unit. The `-O` is needed because the unit has no SFTP:

       scp -O halow_test_setup.sh halow_linktest root@192.168.12.1:/root/

## Part 1: stock firmware

1. On the air unit: `sh /root/halow_test_setup.sh air 4`
2. On the ground unit: `sh /root/halow_test_setup.sh ground 4`
3. Each prints its HaLow interface name. Use it in place of `wlan0` below.
4. From the ground unit, check they have joined: `ping -c 3 10.77.0.1`
5. Wait 2 minutes. The stock driver only updates its broadcast speed once a minute.
6. On the ground unit: `/root/halow_linktest recv -i wlan0`
7. On the air unit: `/root/halow_linktest send -i wlan0`

The receiver prints loss each second and a total at the end. The sender prints the delay.

**Check the speed setting worked.** At its slowest speed the radio cannot carry 6 Mb/s. If you see heavy loss with the units in the same room, the speed has not applied. Wait another minute, then check both units still ping.

Do these in order and write down each total:

| Run | Where | Command change |
|---|---|---|
| A | Same room, 3 m apart | none |
| B | 100 m | none |
| C | 500 m | none |
| D | 500 m, less data | `-r 4500` on the sender |
| E | 500 m, longer reach | run setup with `2` in place of `4` on both units, then `-r 4500` |

For the outdoor runs, power the air unit from a USB-C power bank and leave it at head height or above. Start its sender with a long run before you walk away, for example `-t 1800`, and take the ground unit and laptop with you. Start the receiver at each distance and stop it with Ctrl-C to get a total. The sender prints the delay when its run ends.

## Part 2: patched driver, no joining

Flash the patched firmware on both units from the Upgrade page and keep settings. Then:

1. Run Part 1's run A again, to check the patched driver behaves the same.
2. On the air unit: `sh /root/halow_test_setup.sh adhoc air 4`
3. On the ground unit: `sh /root/halow_test_setup.sh adhoc ground 4`
4. Repeat runs A to E.
5. Walk out until video data stops, then walk back. Note how long it takes to return. In Part 1 the ground unit has to join again. Here it should not.

**Known risk:** someone reported a [HaLowLink 2 crash in ad-hoc mode](https://community.morsemicro.com/t/halowlink-2-kernel-panic-in-ad-hoc-mode-with-mm8108-2-0-0-driver/1885) with driver 2.0.0. The thread shows no fix. This uses 2.3.1, which may still have it.

To change the broadcast speed without running setup again:

    echo 3 > /sys/module/morse/parameters/fixed_mcast_mcs

Ad-hoc mode here has no encryption. Use it for test data only.

## Put it back

`sh /root/halow_test_setup.sh undo` restores the unit's settings. To remove the patched firmware, upload the stock 3.4.0 file on the Upgrade page.

If a unit will not start, use its recovery page: connect by Ethernet, hold the mode button while you power it on until the light blinks white, set your computer to 192.168.12.2, and open http://192.168.12.1.

## How the driver change works

The stock driver sends multicast at its slowest speed unless multicast rate control is on, and that copies the speed of the slowest unit that has joined. With `fixed_mcast_mcs` set, multicast data goes out at that speed on the full channel width, once per packet. It does not affect broadcast traffic such as ARP, or anything sent to one unit.

The test uses the address 224.0.0.200 because Linux bridges never filter that range or turn it into one-to-one traffic.

## Build it yourself

    ./build.sh /path/to/empty/folder

It prints where the firmware and test program are. It needs about 20 GB of disk and the packages listed in [Morse Micro's OpenWrt README](https://github.com/MorseMicro/openwrt).

If it stops on `Hash mismatch` for `libiwinfo` or `morse-wavemon`, the source is downloaded from git and repacked, and only the repacked file differs. Set `PKG_MIRROR_HASH:=skip` in that package's Makefile and run `make` again.
