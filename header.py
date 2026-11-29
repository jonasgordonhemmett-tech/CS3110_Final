# Load the data and libraries
import pandas as pd
import numpy as np
# from scipy import stats
# import matplotlib.pyplot as plt
# plt.style.use('seaborn-whitegrid')

def laplace_mech(v, sensitivity, epsilon):
    return v + np.random.laplace(loc=0, scale=sensitivity / epsilon)

def gaussian_mech(v, sensitivity, epsilon, delta):
    return v + np.random.normal(loc=0, scale=sensitivity * np.sqrt(2*np.log(1.25/delta)) / epsilon)

def pct_error(orig, priv):
    return np.abs(orig - priv)/orig * 100.0

def laplace_mech(v, sensitivity, epsilon):
    return v + np.random.laplace(loc=0, scale=sensitivity / epsilon)

# Sens must be L1 sens of vector
def laplace_mech_vec(vec, sensitivity, epsilon):
    return [v + np.random.laplace(loc=0, scale=sensitivity / epsilon) for v in vec]

def gaussian_mech(v, sensitivity, epsilon, delta):
    return v + np.random.normal(loc=0, scale=sensitivity * np.sqrt(2*np.log(1.25/delta)) / epsilon)

# Sens must be L2 sens of vector
# Or L1, but thas worse
def gaussian_mech_vec(vec, sensitivity, epsilon, delta):
    return [v + np.random.normal(loc=0, scale=sensitivity * np.sqrt(2*np.log(1.25/delta)) / epsilon) for v in vec]

def pct_error(orig, priv):
    return np.abs(orig - priv)/orig * 100.0

def above_threshold(queries, df, T, epsilon):
    T_hat = T + np.random.laplace(loc=0, scale = 2/epsilon)
    
    for idx, q in enumerate(queries):
        nu_i = np.random.laplace(loc=0, scale = 4/epsilon)
        if q(df) + nu_i >= T_hat:
            return idx
    return -1 # the index of the last element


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



fraudTest = pd.read_csv("data/large/fraudTest.csv")
fraudTest['trans_date_trans_time'] = pd.to_datetime(fraudTest['trans_date_trans_time'])

fraudTrain = pd.read_csv("data/large/fraudTrain.csv")
fraudTrain['trans_date_trans_time'] = pd.to_datetime(fraudTest['trans_date_trans_time'])

fraudAll = pd.concat([fraudTest, fraudTrain], axis=0)
