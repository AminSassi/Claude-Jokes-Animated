# her waist and tops, from the untucked files: trousers, tuck, middle line
B=Bottom_Wide,Bottom_Jeans,Bottom_Crop; T=Top_Knit,Top_Tee,Top_Turtleneck,Top_Blouse; b=../build
( python $b/midline.py tc_untucked.glb _c1.glb $B && python $b/tuck.py _c1.glb _c2.glb $B $T && python $b/midline.py _c2.glb test_closet_woman.glb $T,Top_Jumper ) > _c.log 2>&1 &
( python $b/facefix.py woman_untucked.glb _w0.glb && python $b/midline.py _w0.glb _w1.glb Trousers && python $b/tuck.py _w1.glb _w2.glb Trousers Shirt && python $b/midline.py _w2.glb woman_test.glb Shirt,Body ) > _w.log 2>&1 &
wait; grep -i "error\|assert" _c.log _w.log; echo built
