// Exploded view of the PS chip from the profile banner.
// openscad --export-format binstl -o ps-chip.stl ps-chip.scad
// An illustration for the 3D viewer. The four layers are intentionally separate.
$fn = 24;
gap = 10;
pcb = 15 + gap * .7;
core = pcb + 6 + gap;
lid = core + 11 + gap;

module plate(width, height, radius, bevel) {
    // Rings at either end of the bevel keep all four sides planar.
    hull() {
        for (x = [-1, 1], y = [-1, 1])
            translate([x*(width/2-radius), y*(width/2-radius), 0]) {
                translate([0, 0, bevel])
                    cylinder(h=height-2*bevel, r=radius);
                cylinder(h=height, r=radius-bevel);
            }
    }
}

module heatsink() {
    color("#323C4A") difference() {
        plate(72, 15, 7, 1);
        for (side = [0:90:270])
            rotate([0, 0, side])
                for (x = [-25:2.5:25])
                    translate([x, -34, 8.5]) cube([1.5, 9, 15], center=true);
    }
    color("#738499") translate([0, 0, 14.8]) plate(51, 2, 4, .4);
    // Status lights on the front corner
    for (a = [20, 45, 70])
        color("#BFE8FF") translate([29, -29, 8]) rotate([0, 0, -a])
            translate([6.4, 0, 0]) rotate([0, 90, 0]) cylinder(h=1, r=.8, $fn=12);
}

module board() {
    color("#172943") plate(70, 2.5, 6, .5);
    color("#8DABCC") translate([0, 0, 2.3]) plate(34, 2.5, 2, .5);
    color("#172943") translate([0, 0, 4.6]) plate(29, 1.5, 1.5, .35);
    for (side=[0:90:270]) rotate([0, 0, side]) {
        for (x=[-21:14:21])
            color("#323C4A") translate([x, -24, 3.6]) cube([10, 7, 2.8], center=true);
        for (x=[-24:4:24])
            color("#A0B6C4") translate([x, -31, 3.0]) cube([2, 2, 1.6], center=true);
        color("#8DABCC") translate([28, 28, 2]) cylinder(r=2.3, h=1.2, $fn=12);
    }
}

module optical_layer() {
    color("#248BFF", .76) plate(72, 9, 7, 1.4);
    color("#BBEDFF") translate([0, 0, 8.85]) plate(27, 1.8, 2, .5);
    color("#2282FF") translate([0, 0, 10.5]) plate(22, .8, 1, .3);
    color("#B3EFFF") for (side=[0:90:270]) rotate([0, 0, side])
        for (i=[-2:2]) translate([4*i, -13, 8.75]) linear_extrude(.7)
            polygon([[-.7, 0],[.7, 0],[.7, -4],[.7+i*4, -11],
                     [.7+i*4, -18],[-.7+i*4, -18],[-.7+i*4, -11],[-.7, -4]]);
}

module monogram() {
    // Slanted, solid letterforms without a platform font dependency.
    multmatrix([[1,.26,0,-2.6],[0,1,0,-10],[0,0,1,0],[0,0,0,1]]) {
        difference() {
            polygon([[-21,0],[-15,0],[-15,6],[-6,6],[-3,7],[-1,10],[-1,17],[-4,20],[-21,20]]);
            polygon([[-15,11],[-8,11],[-7,12],[-7,15],[-15,15]]);
        }
        polygon([[1,0],[17,0],[21,3],[21,10],[18,12],[7,12],[7,15],[21,15],[21,20],
                 [5,20],[1,17],[1,10],[4,8],[15,8],[15,5],[1,5]]);
    }
}

module cover() {
    color("#4A5668") difference() {
        plate(73, 8.5, 7.5, 1.1);
        for (x=[-7.5:2.5:7.5])
            translate([x,30.5,8]) cube([1.25,5,3],center=true);
    }
    color("#D6E5F5") translate([0,0,8.3]) rotate([0,0,45]) linear_extrude(2.3) monogram();
}

rotate([0,0,-45]) {
    heatsink();
    translate([0,0,pcb]) board();
    translate([0,0,core]) optical_layer();
    translate([0,0,lid]) cover();
}
