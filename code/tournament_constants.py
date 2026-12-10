from fractions import Fraction as F
from itertools import product

# Table-ribbon constants do not depend on n on the listed boxes.
a_min,a_max=F(11,10),F(7,5)
b_min,b_max=F(23,25),F(6,5)
qmax=b_max/(b_max+a_min)
assert qmax==F(12,23) and 1-qmax>F(2,5)
# L_-=3(n−2) while p_max>=2/[5(n−2)]; the factor n−2 cancels.
assert 3*F(2,5)==F(6,5)
assert F(6,5)-F(11,10)==F(1,10)>0
# K_n=(16n−23)/10 and current cap=(11n−11)/10.
K=(16,-23); C=(11,-11)
cross=tuple(22*a-25*b for a,b in zip(K,C))
assert cross==(77,-231) and 3*cross[0]+cross[1]==0
# Inactive loss against large sink, L_-=3(n−2), so at B<0, z_sink/M<11/30.
assert F(11,30)<1
g=F(3,22)
assert 1+g==F(25,22) and g/(1+g)==F(3,25)
print('PASS n>=3 sharp enough rational constants: other quit >2/5, '
      'certainty gain >= Q/10, ratio >=25/22, hazard clock >=3/25.')