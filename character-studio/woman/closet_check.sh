# every garment of a closet, in every move: bash closet_check.sh man|woman
cd ../woman; rm -f cl_$1_*.txt
r(){ python ../build/contact_audit.py $1_test.glb --closet test_closet_$1.glb --wear $3 | grep -v "^pass\|^$" > cl_$1_$2.txt; echo "== $1 $3"; cat cl_$1_$2.txt; }
if [ $1 = man ]; then r man 1 Top_Jumper,Bottom_Jeans,Shoes_Sneakers; r man 2 Top_Tee,Bottom_Suit,Shoes_Boots,Skin_Arms; r man 3 Top_Turtleneck,Bottom_Jeans,Shoes_Sneakers
else r woman 1 Top_Jumper,Bottom_Jeans,Shoes_Sneakers; r woman 2 Top_Blouse,Bottom_Crop,Shoes_Flats,Skin_Ankles; r woman 3 Top_Tee,Bottom_Wide,Shoes_Boots,Skin_Arms; r woman 4 Top_Turtleneck,Bottom_Jeans,Shoes_Boots; fi; echo "[$SECONDS s]"
