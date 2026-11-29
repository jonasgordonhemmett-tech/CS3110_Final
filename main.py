from header import *

# def avg_amt(epsilon):
#     noisy_sum = laplace_mech(fraudAll['amt'].sum(), sensitivity=120, epsilon=epsilon/2)
#     noisy_count = laplace_mech(len(fraudAll), sensitivity=1, epsilon=epsilon/2)
#     return noisy_sum / noisy_count

def noisy_col_sum(df, col, epsilon, rg=range(1, 1000)):
    epsilon_i = epsilon/2
    b = rg[pick_b(epsilon_i, df, col, rg)]
    noisy_sum = laplace_mech(df[col].clip(lower=0, upper=b).sum(), b, epsilon_i)
    return noisy_sum

def noisy_cnt(df, epsilon):
    noisy_count = laplace_mech(len(df), 1, epsilon)
    return noisy_count


def noisy_col_avg(df, col, epsilon, rg=range(1, 1000)):
    epsilon_i = epsilon/2

    noisy_sum = noisy_col_sum(df, col, epsilon_i, rg)
    noisy_count = noisy_cnt(df, epsilon_i)
    noisy_avg = noisy_sum / noisy_count
    
    return noisy_avg

def noisy_tar_avg(df, epsilon, target="all"):
    if target == "all":
        pass
    elif target.count("/") == 2:
        target_day= pd.to_datetime(target).date()
        df = df[df['trans_date_trans_time'].dt.date == target_day]
    elif target.count("/") == 1:
        target_month= pd.to_datetime(target,  format="%m/%y").date()
        df = df[df['trans_date_trans_time'].dt.date == target_day]
    # day = pd.to_datetime(target).to_period(p)
    # day_df = df[fraudTest['trans_date_trans_time'].dt.to_period(p)== day]

    # print(noisy_col_avg(day_df, "amt", epsilon, rg=range(1, 25000, 10)))

# print(f"True avg amt: {fraudTest['amt'].mean()}")
# print(f"Noisy avg amt: {noisy_col_avg(fraudTest, 'amt', 1, rg=range(1, 25000, 10))}")

noisy_day_avg(fraudTest, "2020-06-21", 1)
noisy_day_avg(fraudTest, "2020-06-21", 1)