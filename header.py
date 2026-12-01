# Functions from class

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


# def report_noisy_max(R, score, sensitivity, epsilon):
#     scores = [score(r) for r in R]
#     noisy_scores = [laplace_mech(s, sensitivity=sensitivity, epsilon=epsilon) for s in scores]

#     max_idx = np.argmax(noisy_scores)
#     return R[max_idx]


fraudTest = pd.read_csv("data/large/fraudTest.csv")
fraudTest['trans_date_trans_time'] = pd.to_datetime(fraudTest['trans_date_trans_time'])

fraudTrain = pd.read_csv("data/large/fraudTrain.csv")
fraudTrain['trans_date_trans_time'] = pd.to_datetime(fraudTest['trans_date_trans_time'])

fraudAll = pd.concat([fraudTest, fraudTrain], axis=0)
