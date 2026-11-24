#ifndef CAR_H_
#define CAR_H_

#include <bits/stdc++.h>

class Car {
private:
  int year, price, miles, seats;
  float lati, longi, est_mpg;
  std::string make, model, inv_type, dealer_name, vin, drive_type, fuel_type,
      vehicle_type;

public:
  std::string to_string(Car &c) {
    return std::to_string(c.year) + " " + c.make + " " + c.model + " is a " +
           c.inv_type + " " + c.fuel_type + " " + c.drive_type + " " +
           c.vehicle_type + " with " + std::to_string(c.seats) +
           " seats. Costs $" + std::to_string(c.price) +
           ", mpg approximately " + std::to_string(c.est_mpg) + ". Sold by " +
           c.dealer_name + " " +
           // std::to_string(distance(c.lati,c.longi, ORIGIN)) + " miles from
           // origin. ";
           std::to_string(c.lati + c.longi) + " miles from origin. ";
  }
};

#endif
