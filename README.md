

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

Resources: recommendation systems (wikipedia), netflix 
problem.

