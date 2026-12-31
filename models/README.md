# PS in 3D

[Rotate the chip](ps-chip.stl) · [OpenSCAD source](ps-chip.scad) · [Back to my profile](https://github.com/Pushkar-Shahi)

<p align="center">
  <a href="ps-chip.stl">
    <picture>
      <source media="(prefers-reduced-motion: reduce)" srcset="ps-still.webp" />
      <img src="ps-spin.webp" width="500" alt="The PS chip rotating through a full turn. Its four layers draw together and spread apart." />
    </picture>
  </a>
</p>

The chip in my profile banner has four parts. A cover with my initials sits above a blue optical layer, a circuit board and a finned heat sink.

The animation shows how the layers fit together. To inspect them from any angle, open the [interactive model](ps-chip.stl) and drag to rotate. The STL contains the geometry, so GitHub shows it in a single colour.

To change the spacing, open [ps-chip.scad](ps-chip.scad) in OpenSCAD and adjust `gap`. Render with **F6**, then export the STL.
