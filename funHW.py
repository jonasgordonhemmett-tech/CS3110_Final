from funsClass import *

def pick_b(epsilon, df, col, rg=range(1, 1000)):
    def make_query(b):
        def q(df):
            # Return positive val if plateau is reached
            sum1 = df[col].clip(lower=0, upper=b).sum() # sens of b, not 1
            sum2 = df[col].clip(lower=0, upper=b-1).sum() # sens of b, not 1
            return sum2 - sum1 # sens of 1, taking diff between 2 summations. 
        return q
    queries = [make_query(b) for b in rg]
    b = above_threshold(queries, df,T=0, epsilon=epsilon)
    return b


def max_of_col(df, column, epsilon, T=0):
    def make_query(b, column):
        def q(df):
            # Number of people greater than b
            count = len(df[df[column] > b])

            # above_threshold finds the first query that is above the treshold, so to find the first query below the threshold multiply the count by -1
            # Values increase until they reach 0
            count *= -1
            return count
        return q
    r = [i ** 2 for i in range(1500)] 

    queries = [make_query(b, column) for b in r]

    # Stops at the index of the first query with T People
    idx = above_threshold(queries=queries, df=df, T=T, epsilon=epsilon)
    if idx is None or idx < 0:
        return 0
    return r[idx]   


# New functions
def do_noisy_col_sum(df, col, epsilon, rg=range(1, 1000)):
    epsilon_i = epsilon/2
    b = rg[pick_b(epsilon_i, df, col, rg)]
    noisy_sum = laplace_mech(df[col].clip(lower=0, upper=b).sum(), b, epsilon_i)
    return noisy_sum

def do_noisy_len(df, epsilon):
    true_len = len(df)
    noisy_len = laplace_mech(true_len, 1, epsilon)
    return noisy_len

def do_noisy_col_count(df, col, epsilon):
    True_count = len(df[df[col] != 0])
    noisy_count = laplace_mech(True_count, 1, epsilon)
    return noisy_count

    
def do_noisy_col_avg(df, col, epsilon, rg=range(1, 1000)):
    epsilon_i = epsilon/2

    noisy_sum = do_noisy_col_sum(df, col, epsilon_i, rg)
    noisy_count = do_noisy_col_count(df, col, epsilon_i)
    noisy_avg = noisy_sum / noisy_count
    
    return noisy_avg

def do_noisy_col_max(df, col, epsilon):
    noisy_max = max_of_col(df, col, epsilon)
    return noisy_max