#include "algorithm.cc"
#include "car.h"
#include <iostream>

struct Input {
  std::string type;
  std::vector<int> weights;
  //...
  int rank_size;
};

const std::vector<Car> dataset;

std::vector<Car> rank(Input input) {
  if (input.weights.size())
    return weighted_sum(input.weights, dataset, input.rank_size);
  return {};
}

void print_ranking(std::vector<Car> ranking) {
  for (Car &c : ranking)
    std::cout << c.to_string(c) << "\n";
}

int main() {
  while (1) {
    std::cout << inputstr;
    int i;
    std::cin >> i;

    Input input;
    switch (i) {
    case -1:
      std::cout << "Terminating program. \n";
      exit(0);
    case 0:
      // get weights
      break;
    case 1:
      // other algorithm
      break;
    default:
      std::cout << "Invalid option given, try again.\n";
      continue;
    }

    std::vector<Car> ranking = rank(input);
    print_ranking(ranking);
  }
}
