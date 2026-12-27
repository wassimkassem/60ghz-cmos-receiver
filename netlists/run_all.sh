#!/bin/bash
# Runs every final simulation of the report with Spectre and packs the results.
# Start in a directory that holds rx_final3.scs (the complete receiver, no analyses).
# The include line at the top of each netlist reads PDK_ROOT/refPDK/hspice/reference_models.inc;
# replace PDK_ROOT with the path of the 90-nm reference kit before running (see README).
F=rx_final3.scs
sed -n '1,/^ends mline/p' $F > hdr.scs; sed -n '/^VDD /p' $F >> hdr.scs

# ---- complete receiver: compression (transient), nominal point, tuning sweep
sed 's/type=dc pacmag=1/type=sine freq=60.3G dbm=prf/' $F > rxp.scs
cp $F rx.scs; cp $F rxv.scs
cat >> rxp.scs << 'EOF'
swp sweep param=prf values=[-50 -40 -35 -32 -30 -29 -28 -27 -26 -24 -20] {
  tr tran stop=24n maxstep=0.5p
}
save a b lop lon lopm lonm in rfg grf lno bbp bbn o1p o1n outp outn s tap VDD:p
EOF
cat >> rx.scs << 'EOF'
dcw dc
dcop dc oppoint=rawfile
sp1 sp ports=[PIN POUT] start=40G stop=80G step=0.25G
pss1 (a b) pss fund=60G harms=10 errpreset=moderate tstab=4n
pac1 pac sweeptype=relative relharmnum=1 start=10M stop=3G lin=60 maxsideband=2
pac2 pac sweeptype=relative relharmnum=1 start=-3G stop=-10M lin=60 maxsideband=2
pn1 pnoise sweeptype=absolute start=10M stop=3G dec=10 maxsideband=8 iprobe=PIN oprobe=POUT refsideband=1
pn2 (a b) pnoise start=1k stop=100M dec=10 maxsideband=8
EOF
cat >> rxv.scs << 'EOF'
swv sweep param=vc start=0 stop=1.0 step=0.1 {
  dcw dc
  pss1 (a b) pss fund=60G harms=10 errpreset=moderate tstab=4n
  pac1 pac sweeptype=relative relharmnum=1 start=10M stop=3G lin=30 maxsideband=2
  pn1 pnoise sweeptype=absolute start=10M stop=2G dec=5 maxsideband=8 iprobe=PIN oprobe=POUT refsideband=1
  pn2 (a b) pnoise start=10k stop=10M dec=5 maxsideband=8
}
EOF

# ---- block testbenches (lnas.scs, lnab.scs, mixb.scs, mixp.scs, pas.scs are provided ready to run;
#      they were cut from rx_final3.scs with the commands below)
cp hdr.scs lnas.scs; sed -n '/= LNA =/,/^XTM /p' $F >> lnas.scs
cat >> lnas.scs << 'EOF'
POUT2 (rfg 0) port r=50 num=2
spn sp ports=[PIN POUT2] start=40G stop=80G step=0.25G donoise=yes oprobe=POUT2 iprobe=PIN
spk sp ports=[PIN POUT2] start=1G stop=110G step=0.5G
EOF
cp hdr.scs lnab.scs; sed -n '/= LNA =/,/^XTM /p' $F | sed 's/type=dc pacmag=1/type=sine freq=60G dbm=prf mag=1/' >> lnab.scs
sed -n '/^MB0 /p;/^RB0 /p;/^RBG /p;/^RGRF /p;/^MRF /p' $F >> lnab.scs
cat >> lnab.scs << 'EOF'
VS (s 0) vsource dc=0.53
dcl dc
acl ac start=40G stop=80G step=0.25G
swp sweep param=prf values=[-50 -40 -35 -30 -27 -24 -22 -20 -18 -16 -14 -12 -10] {
  pssl pss fund=60G harms=5 errpreset=moderate
}
EOF
cp hdr.scs mixb.scs; sed -n '/= mixer =/,/^POUT /p' $F >> mixb.scs
cat >> mixb.scs << 'EOF'
parameters alo=0.4225
VLOP (lop 0) vsource dc=1.2 type=sine freq=60G ampl=alo
VLON (lon 0) vsource dc=1.2 type=sine freq=60G ampl=alo sinephase=180
CBT (prn rfg) capacitor c=1p
EOF
cp mixb.scs mixp.scs
cat >> mixb.scs << 'EOF'
PRF (prn 0) port r=50 num=1 type=dc pacmag=1
dcm dc
pss1 pss fund=60G harms=10 errpreset=moderate
pac1 pac sweeptype=relative relharmnum=1 start=10M stop=3G lin=60 maxsideband=2
pn1 pnoise sweeptype=absolute start=10M stop=3G dec=10 maxsideband=8 iprobe=PRF oprobe=POUT refsideband=1
EOF
cat >> mixp.scs << 'EOF'
PRF (prn 0) port r=50 num=1 type=sine freq=60.4G dbm=prf
swp sweep param=prf values=[-45 -35 -30 -26 -23 -20 -18 -16 -14 -12 -10] {
  tr tran stop=14n maxstep=0.5p
}
save prn rfg grf bbp bbn o1p o1n outp outn s VDD:p
EOF
cp hdr.scs pas.scs
cat >> pas.scs << 'EOF'
parameters vcc=0.5
VGV (gv 0) vsource dc=0.486 mag=1
RVT (gv gva) resistor r=11.5
MVT (vx gva vx 0) N w=40u l=100n
VX (vx 0) vsource dc=vcc
VGI (gi 0) vsource dc=0.486 mag=1
MVI (vx gi vx 0) N w=40u l=100n
VGC1 (c1t 0) vsource dc=0 mag=1
XCT1 (c1t 0) cmim_2t l=17u w=17u
VGC2 (c2t 0) vsource dc=0 mag=1
XCT2 (c2t 0) cmim_2t l=150u w=150u
save VGV:p VGI:p VGC1:p VGC2:p
acv ac freq=60G param=vcc start=0 stop=1.2 step=0.05
acf ac start=0.1G stop=100G dec=20
EOF

for n in pas lnas lnab mixb mixp rx rxv rxp; do
  spectre -format psfascii $n.scs -raw $n.raw +log $n.log > /dev/null 2>&1
  echo $n; grep -iE "completes with" $n.log
done
tar czf final_results.tar.gz *.raw *.log
