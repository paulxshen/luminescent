v {xschem version=3.4.6 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {8x200G PAM4 Tx (DR8): laser -> 1x8 MMI tree -> 8 x (wg, ring mod, SSC)} -80 -240 0 0 0.6 0.6 {}
T {mirrors netlist() in ../tx.py; ports as layouts/pam4_tx.py. h1 h2 heater, g = p, s = n (reverse bias: s > g)} -80 -190 0 0 0.3 0.3 {}
C {devices/ipin.sym} -80 840 0 0 {name=p_laser lab=laser}
N -80 840 -40 840 {}
C {ssc.sym} 0 840 0 1 {name=laser_cpl}
N 40 840 120 840 {}
C {mmi1x2.sym} 160 840 0 0 {name=s0}
N 200 820 260 820 {}
N 260 820 260 360 {}
N 260 360 320 360 {}
N 200 860 260 860 {}
N 260 860 260 1320 {}
N 260 1320 320 1320 {}
C {mmi1x2.sym} 360 360 0 0 {name=s1_0}
N 400 340 460 340 {}
N 460 340 460 120 {}
N 460 120 520 120 {}
N 400 380 460 380 {}
N 460 380 460 600 {}
N 460 600 520 600 {}
C {mmi1x2.sym} 360 1320 0 0 {name=s1_1}
N 400 1300 460 1300 {}
N 460 1300 460 1080 {}
N 460 1080 520 1080 {}
N 400 1340 460 1340 {}
N 460 1340 460 1560 {}
N 460 1560 520 1560 {}
C {mmi1x2.sym} 560 120 0 0 {name=s2_0}
N 600 100 660 100 {}
N 660 100 660 0 {}
N 660 0 720 0 {}
N 600 140 660 140 {}
N 660 140 660 240 {}
N 660 240 720 240 {}
C {mmi1x2.sym} 560 600 0 0 {name=s2_1}
N 600 580 660 580 {}
N 660 580 660 480 {}
N 660 480 720 480 {}
N 600 620 660 620 {}
N 660 620 660 720 {}
N 660 720 720 720 {}
C {mmi1x2.sym} 560 1080 0 0 {name=s2_2}
N 600 1060 660 1060 {}
N 660 1060 660 960 {}
N 660 960 720 960 {}
N 600 1100 660 1100 {}
N 660 1100 660 1200 {}
N 660 1200 720 1200 {}
C {mmi1x2.sym} 560 1560 0 0 {name=s2_3}
N 600 1540 660 1540 {}
N 660 1540 660 1440 {}
N 660 1440 720 1440 {}
N 600 1580 660 1580 {}
N 660 1580 660 1680 {}
N 660 1680 720 1680 {}
C {waveguide.sym} 760 0 0 0 {name=wg7 length=2000.0}
N 800 0 880 0 {}
C {ring_mod.sym} 960 0 0 0 {name=rm7 gap=0.29}
N 1040 0 1120 0 {}
C {ssc.sym} 1160 0 0 0 {name=cpl7}
N 1200 0 1240 0 {}
C {devices/opin.sym} 1240 0 0 0 {name=p_tx7 lab=tx7}
N 900 -100 900 -120 {}
C {devices/iopin.sym} 900 -120 3 0 {name=p_L7_h1 lab=L7_h1}
N 940 -100 940 -120 {}
C {devices/iopin.sym} 940 -120 3 0 {name=p_L7_h2 lab=L7_h2}
N 980 -100 980 -120 {}
C {devices/iopin.sym} 980 -120 3 0 {name=p_L7_g lab=L7_g}
N 1020 -100 1020 -120 {}
C {devices/iopin.sym} 1020 -120 3 0 {name=p_L7_s lab=L7_s}
C {waveguide.sym} 760 240 0 0 {name=wg6 length=2000.0}
N 800 240 880 240 {}
C {ring_mod.sym} 960 240 0 0 {name=rm6 gap=0.29}
N 1040 240 1120 240 {}
C {ssc.sym} 1160 240 0 0 {name=cpl6}
N 1200 240 1240 240 {}
C {devices/opin.sym} 1240 240 0 0 {name=p_tx6 lab=tx6}
N 900 140 900 120 {}
C {devices/iopin.sym} 900 120 3 0 {name=p_L6_h1 lab=L6_h1}
N 940 140 940 120 {}
C {devices/iopin.sym} 940 120 3 0 {name=p_L6_h2 lab=L6_h2}
N 980 140 980 120 {}
C {devices/iopin.sym} 980 120 3 0 {name=p_L6_g lab=L6_g}
N 1020 140 1020 120 {}
C {devices/iopin.sym} 1020 120 3 0 {name=p_L6_s lab=L6_s}
C {waveguide.sym} 760 480 0 0 {name=wg5 length=2000.0}
N 800 480 880 480 {}
C {ring_mod.sym} 960 480 0 0 {name=rm5 gap=0.29}
N 1040 480 1120 480 {}
C {ssc.sym} 1160 480 0 0 {name=cpl5}
N 1200 480 1240 480 {}
C {devices/opin.sym} 1240 480 0 0 {name=p_tx5 lab=tx5}
N 900 380 900 360 {}
C {devices/iopin.sym} 900 360 3 0 {name=p_L5_h1 lab=L5_h1}
N 940 380 940 360 {}
C {devices/iopin.sym} 940 360 3 0 {name=p_L5_h2 lab=L5_h2}
N 980 380 980 360 {}
C {devices/iopin.sym} 980 360 3 0 {name=p_L5_g lab=L5_g}
N 1020 380 1020 360 {}
C {devices/iopin.sym} 1020 360 3 0 {name=p_L5_s lab=L5_s}
C {waveguide.sym} 760 720 0 0 {name=wg4 length=2000.0}
N 800 720 880 720 {}
C {ring_mod.sym} 960 720 0 0 {name=rm4 gap=0.29}
N 1040 720 1120 720 {}
C {ssc.sym} 1160 720 0 0 {name=cpl4}
N 1200 720 1240 720 {}
C {devices/opin.sym} 1240 720 0 0 {name=p_tx4 lab=tx4}
N 900 620 900 600 {}
C {devices/iopin.sym} 900 600 3 0 {name=p_L4_h1 lab=L4_h1}
N 940 620 940 600 {}
C {devices/iopin.sym} 940 600 3 0 {name=p_L4_h2 lab=L4_h2}
N 980 620 980 600 {}
C {devices/iopin.sym} 980 600 3 0 {name=p_L4_g lab=L4_g}
N 1020 620 1020 600 {}
C {devices/iopin.sym} 1020 600 3 0 {name=p_L4_s lab=L4_s}
C {waveguide.sym} 760 960 0 0 {name=wg3 length=2000.0}
N 800 960 880 960 {}
C {ring_mod.sym} 960 960 0 0 {name=rm3 gap=0.29}
N 1040 960 1120 960 {}
C {ssc.sym} 1160 960 0 0 {name=cpl3}
N 1200 960 1240 960 {}
C {devices/opin.sym} 1240 960 0 0 {name=p_tx3 lab=tx3}
N 900 860 900 840 {}
C {devices/iopin.sym} 900 840 3 0 {name=p_L3_h1 lab=L3_h1}
N 940 860 940 840 {}
C {devices/iopin.sym} 940 840 3 0 {name=p_L3_h2 lab=L3_h2}
N 980 860 980 840 {}
C {devices/iopin.sym} 980 840 3 0 {name=p_L3_g lab=L3_g}
N 1020 860 1020 840 {}
C {devices/iopin.sym} 1020 840 3 0 {name=p_L3_s lab=L3_s}
C {waveguide.sym} 760 1200 0 0 {name=wg2 length=2000.0}
N 800 1200 880 1200 {}
C {ring_mod.sym} 960 1200 0 0 {name=rm2 gap=0.29}
N 1040 1200 1120 1200 {}
C {ssc.sym} 1160 1200 0 0 {name=cpl2}
N 1200 1200 1240 1200 {}
C {devices/opin.sym} 1240 1200 0 0 {name=p_tx2 lab=tx2}
N 900 1100 900 1080 {}
C {devices/iopin.sym} 900 1080 3 0 {name=p_L2_h1 lab=L2_h1}
N 940 1100 940 1080 {}
C {devices/iopin.sym} 940 1080 3 0 {name=p_L2_h2 lab=L2_h2}
N 980 1100 980 1080 {}
C {devices/iopin.sym} 980 1080 3 0 {name=p_L2_g lab=L2_g}
N 1020 1100 1020 1080 {}
C {devices/iopin.sym} 1020 1080 3 0 {name=p_L2_s lab=L2_s}
C {waveguide.sym} 760 1440 0 0 {name=wg1 length=2000.0}
N 800 1440 880 1440 {}
C {ring_mod.sym} 960 1440 0 0 {name=rm1 gap=0.29}
N 1040 1440 1120 1440 {}
C {ssc.sym} 1160 1440 0 0 {name=cpl1}
N 1200 1440 1240 1440 {}
C {devices/opin.sym} 1240 1440 0 0 {name=p_tx1 lab=tx1}
N 900 1340 900 1320 {}
C {devices/iopin.sym} 900 1320 3 0 {name=p_L1_h1 lab=L1_h1}
N 940 1340 940 1320 {}
C {devices/iopin.sym} 940 1320 3 0 {name=p_L1_h2 lab=L1_h2}
N 980 1340 980 1320 {}
C {devices/iopin.sym} 980 1320 3 0 {name=p_L1_g lab=L1_g}
N 1020 1340 1020 1320 {}
C {devices/iopin.sym} 1020 1320 3 0 {name=p_L1_s lab=L1_s}
C {waveguide.sym} 760 1680 0 0 {name=wg0 length=2000.0}
N 800 1680 880 1680 {}
C {ring_mod.sym} 960 1680 0 0 {name=rm0 gap=0.29}
N 1040 1680 1120 1680 {}
C {ssc.sym} 1160 1680 0 0 {name=cpl0}
N 1200 1680 1240 1680 {}
C {devices/opin.sym} 1240 1680 0 0 {name=p_tx0 lab=tx0}
N 900 1580 900 1560 {}
C {devices/iopin.sym} 900 1560 3 0 {name=p_L0_h1 lab=L0_h1}
N 940 1580 940 1560 {}
C {devices/iopin.sym} 940 1560 3 0 {name=p_L0_h2 lab=L0_h2}
N 980 1580 980 1560 {}
C {devices/iopin.sym} 980 1560 3 0 {name=p_L0_g lab=L0_g}
N 1020 1580 1020 1560 {}
C {devices/iopin.sym} 1020 1560 3 0 {name=p_L0_s lab=L0_s}
