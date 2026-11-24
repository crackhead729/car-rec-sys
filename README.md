381 Project Specification

This file will be a rough outline of the specifications
for this project.

We seek to create a car recommendation system that
receives certain user preferences and outputs a ranking
of static car data. To do this, we need to eventually
do the following:

    Obtain data containing several features, including:
        location (for calculating distance),
        price / TCO,
        equipment (num seats, gas/electric/hybrid),
        fuel efficiency,
        "reliability" (for used cars?),
        total mileage,
        techspec, availability, ...

    Decide on ranking strategies:
        tf-idf,
        cosine similarity,
        heuristic,
        weighted sum,
        score function/topsis,
        etc.
    Make model implementing strategies, and output
    results in a legible format.

Data is from visor.vin (make,vin,used/new,price,location,miles),
https://visor.vin/search/listings?geo_origin_kind=postal_code&geo_origin_country=US&geo_origin_value=%2298028%22&geo_mode=radius&geo_distance_value=200&geo_distance_unit=mi&q=kenmore&q_by=place&price_max=60000&miles_max=75000

NHTSA for technical specs,

fuelefficiency.gov for mpg stats.

Resources: recommendation systems (wikipedia), netflix 
problem.

Build command:
cmake -B build
cmake --build build -j



