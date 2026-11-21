// Golden Wolves - BAUER hockey-stick wall bracket (standalone), sized for ONE Bambu H2C plate.
// The stick is a single flat piece (about 296 x 190 x 16 mm) with a realistic blade turned up at
// the end: rounded heel, tapered blade with a rounded toe, and a tape wrap. BAUER is inlaid flush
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
SH_L   = 212;   // shaft length out from the wall face (x = 0)
INSET  = 0.6;   // BAUER inlay depth on each face
EX     = 150;   // where the sign hangs; loops at EX -/+ 40
LOOPS  = [EX - 40, EX + 40];

// ---------- blade ----------
// blade frame: heel corner P0, running up and out at BLADE_A; v measured from the bottom edge
BLADE_A = 52;   BLADE_L = 150;   BLADE_H = 54;   TOE_H = 50;
P0 = [SH_L + 4, -SH_H/2 - 4];
D  = [cos(BLADE_A), sin(BLADE_A)];
NRM = [-sin(BLADE_A), cos(BLADE_A)];
function bp(u, v) = P0 + u*D + v*NRM;
function bh(u) = BLADE_H + (TOE_H - BLADE_H)*u/BLADE_L;          // blade gets a little lower toward the toe
TOE_TOP = 30;  TOE_BOT = 9;  HEEL_R = 6;                         // classic round toe: big top radius, small bottom radius
module blade2d() {
    N = 30;
    offset(delta = 0.01) polygon(concat(      // the tiny offset cleans up repeated points where the curves join
        [for (i = [0:8]) let(a = 180 + 90*i/8) bp(HEEL_R + HEEL_R*cos(a), HEEL_R + HEEL_R*sin(a))],           // heel corner
        [for (i = [0:N]) let(u = HEEL_R + (BLADE_L - TOE_BOT - HEEL_R)*i/N) bp(u, 0.012*u*(BLADE_L-u)/BLADE_L)],  // bottom edge, a touch of rocker
        [for (i = [0:8]) let(a = -90 + 90*i/8) bp(BLADE_L - TOE_BOT + TOE_BOT*cos(a), TOE_BOT + TOE_BOT*sin(a))],    // bottom toe corner
        [for (i = [0:16]) let(a = 90*i/16) bp(BLADE_L - TOE_TOP + TOE_TOP*cos(a), TOE_H - TOE_TOP + TOE_TOP*sin(a))], // big round top of the toe
        [for (i = [N:-1:0]) let(u = (BLADE_L - TOE_TOP)*i/N) bp(u, bh(u))]                                    // top edge back to the heel
    ));
}
// hosel: the shaft sweeps smoothly into the top of the blade at the heel
module hosel2d() { hull() { translate([SH_L - 46, -SH_H/2]) square([10, SH_H]); intersection() { blade2d(); translate(bp(0, 0)) rotate(BLADE_A) translate([-20, 0]) square([30, BLADE_H]); } } }
module shaft2d() { translate([0, -SH_H/2]) square([SH_L - 30, SH_H]); }
module stick2d() { offset(r = -14) offset(r = 14) { shaft2d(); hosel2d(); blade2d(); } }      // the closing makes a smooth hosel fillet

// tape: black wrap over the middle of the blade, thin yellow seams between the wraps
TAPE_U0 = 22;  TAPE_U1 = 118;  WRAP = 12;  SEAM = 1.6;
module tape_zone() { intersection() { blade2d(); polygon([bp(TAPE_U0, -20), bp(TAPE_U1, -20), bp(TAPE_U1, 80), bp(TAPE_U0, 80)]); } }
module seams() { intersection() { tape_zone(); for (u = [TAPE_U0 + WRAP : WRAP : TAPE_U1 - 2])
    polygon([bp(u, -20), bp(u + SEAM, -20), bp(u + SEAM + 9, 80), bp(u + 9, 80)]); } }

// colours (full thickness): black shaft and tape, yellow blade
module yellow2d() { clean() difference() { intersection() { stick2d(); union() { blade2d(); translate([SH_L - 2, -50]) square([200, 200]); } } difference() { tape_zone(); seams(); } } }
module black2d()  { clean() difference() { stick2d(); yellow2d(); } }
module clean()    { offset(delta = 0.02) offset(delta = -0.02) children(); }   // drops zero-width slivers so the solids close

module bauer() { translate([SH_L/2 + 14, 0]) text("BAUER", size = 19, font = FONT_ITAL, halign = "center", valign = "center"); }

// loops under the shaft (one per strap): a tab with a 28 x 5 mm slot the strap wraps through
module loop2d(x) { difference() {
    translate([x, -13]) offset(r = 4) offset(delta = -4) translate([-19, -26]) square([38, 28]);
    translate([x - 14, -33.5]) square([28, 5]); } }

module plate_y(t, y0 = 0) { translate([0, y0 + t, 0]) rotate([90, 0, 0]) linear_extrude(t) children(); }   // 2D (x, z) -> y0..y0+t

module stick() {
    col("black") difference() {
        plate_y(T, -T/2) { black2d(); for (x = LOOPS) loop2d(x); }
        plate_y(INSET + 0.01, -T/2 - 0.01) bauer();
        plate_y(INSET + 0.01, T/2 - INSET) mirror([1, 0]) translate([-(SH_L + 28), 0]) bauer();
    }
    col("yellow") difference() { plate_y(T, -T/2) yellow2d(); }
    col("yellow") {                                     // BAUER inlays, reading correctly from each side
        plate_y(INSET, -T/2) bauer();
        plate_y(INSET, T/2 - INSET) mirror([1, 0]) translate([-(SH_L + 28), 0]) bauer();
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
