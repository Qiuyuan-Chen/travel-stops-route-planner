[out:json][timeout:60][bbox:42.232,-83.812,42.328,-83.668];
(
  way["highway"~"^(trunk|primary|secondary|tertiary|motorway|residential|unclassified|living_street)$"];
  way["leisure"~"^(garden|park|golf_course|nature_reserve)$"];
  way["natural"~"^(water|wood)$"];
  way["waterway"="river"];
);
out tags geom;
