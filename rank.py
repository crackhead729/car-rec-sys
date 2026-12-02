DATAPATH = "./data/cleaned.jsonl"

welcome = "
    hello!
"

def rank(pref_vector):
    """
    given user feature vector, use cosine similarity to find top-k
    most similar data points according to hard and soft limits, and
    output as ranking.

    hard filters: price, invtype, seats, dist
    
    with cosine similarity, to ensure fair weighting, units must be
    normalized
    with log scaling for prices, 10k and 15k's log ratio is 
    similar to that of 50k and 75k.
    same for miles
    """

def main():
    while True:
        # get user pref
        pref = []
        ranking = rank(pref)
        print(ranking)
if __name__ == "__main__":
    main()


