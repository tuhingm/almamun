r(){ tag=$1; f=$2; shift 2; mkdir -p run/$tag; cp ../../dsge-guide/models/replications/$f.mod run/$tag/; (cd run/$tag && octave --no-gui ../../run_one.m $f $tag "$@" > log.txt 2>&1; [ -f res.json ] && cat res.json || { echo "FAIL $tag"; grep -i error log.txt | head -3; }; echo); }
for R in 0 1 2 3; do r gm$R gali_monacelli_2005 -DRULE=$R; done
r g1 gali_2008_table41 -DRULE=1 -DPHI_PI=1.5 -DPHI_Y=0.125
r g2 gali_2008_table41 -DRULE=1 -DPHI_PI=1.5 -DPHI_Y=0
r g3 gali_2008_table41 -DRULE=1 -DPHI_PI=5 -DPHI_Y=0
r g4 gali_2008_table41 -DRULE=1 -DPHI_PI=1.5 -DPHI_Y=1
r g5 gali_2008_table41 -DRULE=2 -DSD_ZETA=0
r g6 gali_2008_table41 -DRULE=2 -DSD_ZETA=0.63
for m in 1 11 2 3 4; do r s$m closing_small_open_economy -DMODEL=$m; done
