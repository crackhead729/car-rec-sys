#include "car.h"
#include "ranker.cc"
#include <iostream>

const vector<Car> dataset;

int main() {
  while (1) {
    // get input...
    //
    // if input is Ctrl-D (EOF), terminate
    if (EOF)
      exit(0);
    vector<Car> ranking = rank(inputs, dataset);

    // output ranking...
  }
}
