#!/bin/sh
# Run on a HaLowLink 2 over SSH. Puts its HaLow radio on a private test network,
# apart from the normal LAN, and can put everything back.
#
#   halow_test_setup.sh air [mcs]      access point, stock or patched driver
#   halow_test_setup.sh ground [mcs]   joins the air unit
#   halow_test_setup.sh adhoc air|ground [mcs]   no joining, patched driver only
#   halow_test_setup.sh undo
set -e

BACKUP=/etc/halow_test_backup
CHANNEL=28 # US, 8 MHz wide, centered on 916 MHz. 12 and 44 are the other two.
KEY=astra-halow-test

usage() {
	sed -n '2,9s/^# \{0,1\}//p' "$0"
	exit 2
}

mode=$1
[ "$mode" = undo ] || [ "$mode" = air ] || [ "$mode" = ground ] || [ "$mode" = adhoc ] || usage

if [ "$mode" = undo ]; then
	[ -d "$BACKUP" ] || { echo "Nothing to undo"; exit 1; }
	cp "$BACKUP"/wireless "$BACKUP"/network "$BACKUP"/firewall /etc/config/
	rm -r "$BACKUP"
	echo "Restored. Restarting networking now."
	/etc/init.d/network restart
	/etc/init.d/firewall restart
	exit 0
fi

if [ "$mode" = adhoc ]; then
	end=$2
	mcs=${3:-4}
	[ -e /sys/module/morse/parameters/fixed_mcast_mcs ] || {
		echo "Ad-hoc needs the patched firmware on this unit"
		exit 1
	}
else
	end=$mode
	mcs=${2:-4}
fi
case "$end" in
	air) addr=10.77.0.1 ;;
	ground) addr=10.77.0.2 ;;
	*) usage ;;
esac
case "$mcs" in [0-9]) ;; *) usage ;; esac

radio=$(uci show wireless | sed -n "s/^wireless\.\([^.]*\)\.type='morse'\$/\1/p" | head -n 1)
[ -n "$radio" ] || { echo "No HaLow radio found"; exit 1; }

# Always start from the original settings, so the script can be run again.
if [ -d "$BACKUP" ]; then
	cp "$BACKUP"/wireless "$BACKUP"/network "$BACKUP"/firewall /etc/config/
else
	mkdir -p "$BACKUP.new"
	cp /etc/config/wireless /etc/config/network /etc/config/firewall "$BACKUP.new"/
	mv "$BACKUP.new" "$BACKUP"
fi

for iface in $(uci show wireless | sed -n "s/^wireless\.\([^.]*\)\.device='$radio'\$/\1/p"); do
	uci set "wireless.$iface.disabled=1"
done

uci -q batch <<EOF
set wireless.$radio.disabled=0
set wireless.$radio.country=US
set wireless.$radio.channel=$CHANNEL
delete wireless.$radio.s1g_chanbw
delete wireless.$radio.s1g_prim_chwidth
delete wireless.$radio.s1g_prim_1mhz_chan_index
delete wireless.$radio.op_class
set wireless.$radio.enable_mcast_rate_control=1
set wireless.$radio.enable_fixed_rate=1
set wireless.$radio.fixed_mcs=$mcs
set wireless.$radio.fixed_bw=3
set wireless.hltest=wifi-iface
set wireless.hltest.device=$radio
set wireless.hltest.network=hltest
set wireless.hltest.ssid=astra-halow-test
set wireless.hltest.wds=0
set wireless.hltest.powersave=0
set network.hltest=interface
set network.hltest.proto=static
set network.hltest.ipaddr=$addr
set network.hltest.netmask=255.255.255.0
set firewall.hltest=zone
set firewall.hltest.name=hltest
set firewall.hltest.network=hltest
set firewall.hltest.input=ACCEPT
set firewall.hltest.output=ACCEPT
set firewall.hltest.forward=REJECT
EOF

if [ "$mode" = adhoc ]; then
	uci set wireless.hltest.mode=adhoc
	uci set wireless.hltest.encryption=none
else
	[ "$end" = air ] && uci set wireless.hltest.mode=ap || uci set wireless.hltest.mode=sta
	uci set wireless.hltest.encryption=sae
	uci set wireless.hltest.key=$KEY
fi
uci commit wireless
uci commit network
uci commit firewall

/etc/init.d/network restart
/etc/init.d/firewall restart

echo "Waiting for the radio"
for _ in $(seq 30); do
	sleep 2
	dev=$(ip -o -4 addr show | awk -v a="$addr/24" '$4 == a { print $2; exit }')
	[ -n "$dev" ] && break
done
[ -n "$dev" ] || { echo "The HaLow radio did not come up. If this is the ground unit, set up the air unit first. Otherwise see: logread | tail -50"; exit 1; }

if [ -e /sys/module/morse/parameters/fixed_mcast_mcs ]; then
	echo "$mcs" > /sys/module/morse/parameters/fixed_mcast_mcs
	echo "Patched driver: multicast speed set directly"
else
	echo "Stock driver: once both ends have joined, wait 2 minutes for the speed to apply"
fi
echo "Ready. HaLow interface: $dev, address $addr, MCS $mcs"
