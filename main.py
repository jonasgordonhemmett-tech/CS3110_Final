from header import *
from datetime import date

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
        target_month= pd.to_datetime(target,  format="%m/%y").to_period("M")
        df = df[df['trans_date_trans_time'].dt.to_period("M") == target_month]
    elif len(target) == 2:
        current_year = date.today().year
        if target > current_year:
            raise ValueError("Invalid year!")
        else:
            target_year = 2000 + int(target)
            df = df[df['trans_date_trans_time'].dt.year == target_year]
    elif len(target) == 4 and target.isdigit:
        target_year = int(target)
        df = df[df['trans_date_trans_time'].dt.year == target_year]

    return noisy_col_avg(df, "amt", epsilon, rg=range(1, 25000, 10))
    # day = pd.to_datetime(target).to_period(p)
    # day_df = df[fraudTest['trans_date_trans_time'].dt.to_period(p)== day]

    # print(noisy_col_avg(day_df, "amt", epsilon, rg=range(1, 25000, 10)))

# print(f"True avg amt: {fraudTest['amt'].mean()}")
# print(f"Noisy avg amt: {noisy_col_avg(fraudTest, 'amt', 1, rg=range(1, 25000, 10))}")

noisy_tar_avg(fraudTest,1, "20")
noisy_tar_avg(fraudTest,1, "2020")
noisy_tar_avg(fraudTest,1, "11/2020")
noisy_tar_avg(fraudTest,1, "2/11/2020")



