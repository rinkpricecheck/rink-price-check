// Golden Wolves - 14U hockey-stick wall bracket (standalone).
// The stick is a single flat piece (about 420 x 218 x 16 mm) shaped like a real stick: the shaft
// sweeps through a curved hosel into a long blade with a smooth heel and a rounded toe, all black
// with a yellow swoosh. 14U is inlaid flush
// on both faces, so it prints flat with no supports. The wall mount is a separate flange whose
// sleeve the shaft end glues into. Two strap loops under the shaft, 80 mm apart, line up with the
// slots in the paw sign (miami_paw_hanging.scad).
//
// part  = "all" for a coloured preview, or black | yellow for multicolour STL export
// piece = "all" (assembled) | "stick" | "flange" | "keys"; half = "full" | "front" | "back" (see split printing)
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
XB     = 290;   // where the hosel starts to bend up (top edge), measured out from the wall face (x = 0)
INSET  = 0.6;   // 14U inlay depth on each face
EX     = 165;   // where the sign hangs; loops at EX -/+ 40
LOOPS  = [EX - 40, EX + 40];
BX     = 150;   // centre of the 14U lettering on the shaft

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

module label() { translate([BX, 0]) text("14U", size = 21, font = FONT_ITAL, halign = "center", valign = "center"); }

// loops under the shaft (one per strap): a tab with a 28 x 5 mm slot the strap wraps through
module loop2d(x) { difference() {
    translate([x, -13]) offset(r = 4) offset(delta = -4) translate([-19, -26]) square([38, 28]);
    translate([x - 14, -33.5]) square([28, 5]); } }

module plate_y(t, y0 = 0) { translate([0, y0 + t, 0]) rotate([90, 0, 0]) linear_extrude(t) children(); }   // 2D (x, z) -> y0..y0+t

module stick() {
    col("black") difference() {
        plate_y(T, -T/2) { black2d(); for (x = LOOPS) loop2d(x); }
        plate_y(INSET + 0.01, -T/2 - 0.01) label();
        plate_y(INSET + 0.01, T/2 - INSET) mirror([1, 0]) translate([-2*BX, 0]) label();
    }
    col("yellow") difference() { plate_y(T, -T/2) yellow2d(); }
    col("yellow") {                                     // 14U inlays, reading correctly from each side
        plate_y(INSET, -T/2) label();
        plate_y(INSET, T/2 - INSET) mirror([1, 0]) translate([-2*BX, 0]) label();
    }
}

// ---------- wall flange ----------
// back plate on the wall (x = -12..0, 60 x 90 mm) and a sleeve the shaft end slides into and is glued in.
// STICK_SCALE: if the stick gets scaled in the slicer, set this to the same factor so the socket fits the
// scaled shaft - the flange itself stays full size.  FLANGE_HOLES = false leaves the plate solid.
STICK_SCALE = 1;  FLANGE_HOLES = true;
CLR = 0.25;  SLEEVE = 25;  WALLT = 4;
module flange() {
    st = T*STICK_SCALE;  sh = SH_H*STICK_SCALE;
    col("black") difference() {
        union() {
            translate([-12, -30, -45]) cube([12, 60, 90]);
            hull() for (y = [-1, 1], z = [-1, 1])
                translate([0, y*(st/2 + CLR + WALLT - 3), z*(sh/2 + CLR + WALLT - 3)]) rotate([0, 90, 0]) cylinder(r = 3, h = SLEEVE);
        }
        translate([-0.01, -(st/2 + CLR), -(sh/2 + CLR)]) cube([SLEEVE + 1, st + 2*CLR, sh + 2*CLR]);     // socket
        if (FLANGE_HOLES) for (z = [-32, 32]) translate([-13, 0, z]) rotate([0, 90, 0]) { cylinder(d = 5, h = 20); translate([0, 0, 8.5]) cylinder(d1 = 5, d2 = 10, h = 3.6); }
    }
}

// ---------- split printing ----------
// half = "full" | "front" | "back": cut down the middle of the thickness (y = 0) into two 8 mm halves.
// Both halves print the same way - cut face on the bed, outside face up - so both sides of the stick
// come out with the same finish. Three 2.5 mm deep sockets in each cut face (two round, one square, in
// an uneven pattern) take the printed keys, so the halves only fit together one way and line up exactly.
// piece = "keys" : the printed keys (3 + 2 spares).
half = "full";
KEY = 8;  KEY_CLR = 0.15;  KEY_DEPTH = 2.5;  KEY_H = 2*KEY_DEPTH - 0.4;
BLADE_KEY = E + BL*0.55*DIR + BH*0.3*OUT;                           // in the blade, clear of the swoosh
KEYS_AT = [[60, 0, 0], [245, 0, 1], [BLADE_KEY[0], BLADE_KEY[1], 0]];   // [x, z, square?]
module key2d(sq, d) { if (sq) square(d, center = true); else circle(d = d, $fn = 48); }
module key_sockets() {
    for (p = KEYS_AT) translate([p[0], 0, p[1]]) rotate([90, 0, 0])
        linear_extrude(2*KEY_DEPTH, center = true) key2d(p[2], KEY + 2*KEY_CLR);
}
module keys() {       // lying so the front-half print orientation stands them upright
    shapes = [0, 0, 1, 0, 1];
    col("black") for (i = [0 : len(shapes) - 1])
        translate([i*14, 0, 0]) rotate([90, 0, 0]) linear_extrude(KEY_H) key2d(shapes[i], KEY);
}
module cut_half() {
    if (half == "front")     intersection() { children(); translate([-1000, -100, -1000]) cube([2000, 100, 2000]); }
    else if (half == "back") intersection() { children(); translate([-1000, 0, -1000]) cube([2000, 100, 2000]); }
    else children();
}

if (piece == "all" || piece == "stick") cut_half() difference() { stick(); if (half != "full") key_sockets(); }
if (piece == "all" || piece == "flange") flange();
if (piece == "flange_print") rotate([0, 0, -90]) flange();          // turned so the plate builder stands it on its back plate
if (piece == "keys") keys();
