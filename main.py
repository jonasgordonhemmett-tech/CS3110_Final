from header import *

# def avg_amt(epsilon):
#     noisy_sum = laplace_mech(fraudAll['amt'].sum(), sensitivity=120, epsilon=epsilon/2)
#     noisy_count = laplace_mech(len(fraudAll), sensitivity=1, epsilon=epsilon/2)
#     return noisy_sum / noisy_count

def noisy_avg_amt(df, epsilon):
    epsilon_i = epsilon/3
    rg = range(1, 25000, 10)
    b = rg[pick_b(epsilon_i, df, "amt", rg)]

    noisy_sum = laplace_mech(df["amt"].clip(lower=0, upper=b).sum(), b, epsilon_i)
    noisy_count = laplace_mech(len(df), 1, epsilon_i)
    noisy_avg = noisy_sum / noisy_count
    
    return noisy_avg

# print(f"True avg amt: {fraudTest['amt'].mean()}")
# print(f"Noisy avg amt: {noisy_avg_amt(fraudTest, 1)}")

print(fraudTest.groupby(fraudTest['trans_date_trans_time'].dt.day)["amt"].sum())