⍝ Ordered FP64 variant of the CFAL APL source loop for GNU APL.
⍝ The runner sets N and K. Each source contributes to all destinations.
⎕IO←0
⎕PP←17
∇ Run;px;py;pz;vx;vy;vz;ax;ay;az;i;m;t;dt;start;dx;dy;dz;r2;inv;w;out
 px←1○⍳N
 py←2○⍳N
 pz←3○⍳N
 m←1○1.1+⍳N
 vx←vy←vz←N⍴0.0
 dt←0.1
 t←0
 start←⎕FIO[50] 1000000
 →(K=0)/done
step:ax←ay←az←N⍴0.0
 i←0
source:dx←px[i]-px
 dy←py[i]-py
 dz←pz[i]-pz
 r2←((dx×dx)+dy×dy)+dz×dz
 inv←÷(r2+1E¯9)*0.5
 w←m[i]×(inv×inv)×inv
 ax←ax+dx×w
 ay←ay+dy×w
 az←az+dz×w
 i←i+1
 →(i<N)/source
 px←px+dt×vx
 py←py+dt×vy
 pz←pz+dt×vz
 vx←vx+dt×ax
 vy←vy+dt×ay
 vz←vz+dt×az
 t←t+1
 →(t<K)/step
done:⎕←(⎕FIO[50] 1000000)-start
 i←0
print:out←(('%.17g %.17g %.17g',⎕UCS 10) (px[i]) (py[i]) (pz[i])) ⎕FIO[22] 1
 i←i+1
 →(i<N)/print
∇
Run
)OFF
