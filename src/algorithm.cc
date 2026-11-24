#include "car.h"

struct ranking_entry {
  int score;
  Car *ref;
};

std::vector<Car> weighted_sum(const std::vector<int> &weights,
                              const std::vector<Car> &data, int ranking_size) {
  // max-k: min_heap of largest, max-heap or just max element of smallest
  std::priority_queue<ranking_entry, std::vector<ranking_entry>, std::less<Car>>
      min_largest;
  int max_smallest_score;
  std::vector<Car> ranking(ranking_size);
  size_t curr_size = 0;

  for (Car c : data) {
    int wsum = 0;
    for (int i = 0; i < weights.size(); i++)
      wsum += weights[i] * c.field[i];

    if (wsum > max_smallest_score) {
      if (curr_size >= ranking_size) {
        max_smallest_score = min_largest.top().score;
        min_largest.pop();
        curr_size--;
      }
      min_largest.push(ranking_entry{wsum, &c});
      curr_size++;
    }
  }

  for (int i = curr_size - 1; i >= 0; i--) {
    ranking[i] = *min_largest.top().ref;
    min_largest.pop();
  }

  return ranking;
}

std::vector<Car> tfidf(const std::vector<int> &weights,
                       const std::vector<Car> &data, int ranking_size) {
  return NULL;
}
