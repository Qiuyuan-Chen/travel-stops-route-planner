[out:json][timeout:35][bbox:42.240,-83.800,42.320,-83.680];
(
  nwr["amenity"="restaurant"]["name"];
  nwr["tourism"~"^(attraction|museum|gallery|viewpoint|zoo)$"]["name"];
  nwr["leisure"~"^(park|garden)$"]["name"];
);
out center;
