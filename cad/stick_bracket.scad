// Golden Wolves - BAUER hockey-stick wall bracket (standalone), sized for ONE Bambu H2C plate.
// The stick is a single flat piece (about 310 x 215 x 16 mm) shaped like a real stick: the shaft
// sweeps through a curved hosel into a long blade with a smooth heel and a rounded toe, all black
// with a yellow swoosh. BAUER is inlaid flush
// on both faces, so it prints flat with no supports. The wall mount is a separate flange whose
// sleeve the shaft end glues into. Two strap loops under the shaft, 80 mm apart, line up with the
// slots in the paw sign (miami_paw_hanging.scad).
//
// part  = "all" for a coloured preview, or black | yellow for multicolour STL export
// piece = "all" (assembled) | "stick" | "flange"
//
// Units: mm.  X = out from the wall, Z = up, Y = thickness.

part  = "all";
piece = "all";
$fn = 64;
FONT_ITAL = "Liberation Sans:style=Bold Italic";

C = [["black",[0.06,0.06,0.06]], ["yellow",[0.99,0.71,0.02]]];
function rgb(n) = [for (c = C) if (c[0] == n) c[1]][0];
module col(n) { if (part == "all") color(rgb(n)) children(); else if (part == n) children(); }

T      = 16;    // stick thickness
SH_H   = 30;    // shaft height
XB     = 178;   // where the hosel starts to bend up (top edge), measured out from the wall face (x = 0)
INSET  = 0.6;   // BAUER inlay depth on each face
EX     = 140;   // where the sign hangs; loops at EX -/+ 40
LOOPS  = [EX - 40, EX + 40];
BX     = 100;   // centre of the BAUER lettering on the shaft

// ---------- shaft, hosel and blade: one smooth outline, like a real stick ----------
// The top (inside) edge runs straight along the shaft, bends up around a radius RI, then runs
// straight up the blade. The bottom edge follows it at the local width: 30 mm along the shaft,
// swelling through the heel to the blade height, with a slight belly along the blade.
BEND_A = 70;    // how far the blade turns up from the shaft
RI     = 42;    // inside radius of the hosel bend
BL     = 150;   // blade length past the bend (top edge)
BH     = 52;    // blade height at the heel
TOE_H  = 47;    // blade height at the toe
N = 24;
function smooth(x) = x*x*(3 - 2*x);
function inner_arc(t) = [XB + RI*sin(t), SH_H/2 + RI - RI*cos(t)];
E = inner_arc(BEND_A);
DIR = [cos(BEND_A), sin(BEND_A)];
OUT = [sin(BEND_A), -cos(BEND_A)];                                   // from the top edge toward the bottom edge
// the hosel widens in one smooth curve along the top edge: from the shaft width at the start of the
// bend to the full blade height a third of the way up the blade, then a slight belly and taper to the toe
// (measured along the bottom edge, which runs about K times farther than the top edge through the bend,
//  so the edge keeps the same slope going from the bend into the straight blade - no kink)
LA = RI*BEND_A*PI/180;                                               // length of the bend (top edge)
K  = 1 + (SH_H + BH)/2/RI;
GROW = LA*K + 0.33*BL;
function w_at(u, b) = SH_H + (BH - SH_H)*smooth(min(1, u/GROW)) + (TOE_H - BH)*b + 3*sin(180*b);
function w_arc(i)   = w_at(LA*K*i/N, 0);
function w_blade(j) = w_at(LA*K + BL*j/N, j/N);
INNER = concat([[0, SH_H/2]],
               [for (i = [0:N]) inner_arc(BEND_A*i/N)],
               [for (j = [1:N]) E + BL*j/N*DIR]);
OUTER = concat([[0, -SH_H/2]],
               [for (i = [0:N]) let(t = BEND_A*i/N) inner_arc(t) + w_arc(i)*[sin(t), -cos(t)]],
               [for (j = [1:N]) E + BL*j/N*DIR + w_blade(j)*OUT]);
module outline2d() { polygon(concat(INNER, [for (k = [len(OUTER) - 1 : -1 : 0]) OUTER[k]])); }
module toe_zone()  { translate(E + BL*0.6*DIR) rotate(BEND_A) translate([0, -100]) square([200, 200]); }
module stick2d() {                                                    // rounded toe, everything else as drawn
    difference() { outline2d(); toe_zone(); }
    intersection() { offset(r = 16) offset(delta = -16) outline2d(); toe_zone(); }
}

// graphic: a thin yellow swoosh along the blade, like the decal on a real blade
module swoosh2d() {
    pts = [for (j = [3:N-4]) let(f = j/N) E + BL*f*DIR + (BH*0.58 + 5*sin(200*f))*OUT];
    for (k = [0 : len(pts) - 2]) hull() {
        translate(pts[k])   circle(d = 2.4 - 0.8*k/len(pts));
        translate(pts[k+1]) circle(d = 2.4 - 0.8*(k+1)/len(pts));
    }
}

// colours (full thickness): black stick, yellow swoosh
module yellow2d() { clean() intersection() { swoosh2d(); offset(delta = -3) stick2d(); } }
module black2d()  { clean() difference() { stick2d(); yellow2d(); } }
module clean()    { offset(delta = 0.02) offset(delta = -0.02) children(); }   // drops zero-width slivers so the solids close

module bauer() { translate([BX, 0]) text("BAUER", size = 19, font = FONT_ITAL, halign = "center", valign = "center"); }

// loops under the shaft (one per strap): a tab with a 28 x 5 mm slot the strap wraps through
module loop2d(x) { difference() {
    translate([x, -13]) offset(r = 4) offset(delta = -4) translate([-19, -26]) square([38, 28]);
    translate([x - 14, -33.5]) square([28, 5]); } }

module plate_y(t, y0 = 0) { translate([0, y0 + t, 0]) rotate([90, 0, 0]) linear_extrude(t) children(); }   // 2D (x, z) -> y0..y0+t

module stick() {
    col("black") difference() {
        plate_y(T, -T/2) { black2d(); for (x = LOOPS) loop2d(x); }
        plate_y(INSET + 0.01, -T/2 - 0.01) bauer();
        plate_y(INSET + 0.01, T/2 - INSET) mirror([1, 0]) translate([-2*BX, 0]) bauer();
    }
    col("yellow") difference() { plate_y(T, -T/2) yellow2d(); }
    col("yellow") {                                     // BAUER inlays, reading correctly from each side
        plate_y(INSET, -T/2) bauer();
        plate_y(INSET, T/2 - INSET) mirror([1, 0]) translate([-2*BX, 0]) bauer();
    }
}

// ---------- wall flange ----------
// back plate on the wall (x = -12..0) and a sleeve the shaft end slides into and is glued in
CLR = 0.25;  SLEEVE = 25;  WALLT = 4;
module flange() {
    col("black") difference() {
        union() {
            translate([-12, -30, -45]) cube([12, 60, 90]);
            translate([0, 0, 0]) hull() for (y = [-1, 1], z = [-1, 1])
                translate([0, y*(T/2 + CLR + WALLT - 3), z*(SH_H/2 + CLR + WALLT - 3)]) rotate([0, 90, 0]) cylinder(r = 3, h = SLEEVE);
        }
        translate([-0.01, -(T/2 + CLR), -(SH_H/2 + CLR)]) cube([SLEEVE + 1, T + 2*CLR, SH_H + 2*CLR]);     // socket
        for (z = [-32, 32]) translate([-13, 0, z]) rotate([0, 90, 0]) { cylinder(d = 5, h = 20); translate([0, 0, 8.5]) cylinder(d1 = 5, d2 = 10, h = 3.6); }
    }
}

if (piece == "all" || piece == "stick")  stick();
if (piece == "all" || piece == "flange") flange();
