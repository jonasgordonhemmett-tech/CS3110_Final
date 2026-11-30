from header import *
from datetime import date

# def avg_amt(epsilon):
#     noisy_sum = laplace_mech(fraudAll['amt'].sum(), sensitivity=120, epsilon=epsilon/2)
#     noisy_count = laplace_mech(len(fraudAll), sensitivity=1, epsilon=epsilon/2)
#     return noisy_sum / noisy_count

def do_noisy_col_sum(df, cols, epsilon, rg=range(1, 1000)):
    epsilon_i = epsilon/2
    b = rg[pick_b(epsilon_i, df, cols, rg)]
    noisy_sum = laplace_mech(df[cols].clip(lower=0, upper=b).sum(), b, epsilon_i)
    return noisy_sum

def do_noisy_count(df, epsilon):
    noisy_count = laplace_mech(len(df), 1, epsilon)
    return noisy_count


def do_noisy_col_avg(df, cols, epsilon, rg=range(1, 1000)):
    epsilon_i = epsilon/2

    noisy_sum = do_noisy_col_sum(df, cols, epsilon_i, rg)
    noisy_count = do_noisy_count(df, epsilon_i)
    noisy_avg = noisy_sum / noisy_count
    
    return noisy_avg

def do_noisy_tar_avg(df, epsilon, tDate="all", tMerchant="all", positive=True):
    if tMerchant != "all":
        if tMerchant in df["merchant"].values:
            df = df[df["merchant"] == tMerchant]
        else:
            print("Merchant not found!")
            return None

    now = pd.Timestamp.now()
    now_day = now.date()
    now_month = now.to_period("M")
    now_year = now.year
    if not tDate == "all":
        try:
            if tDate.count("/") == 2:
                target_day= pd.to_datetime(tDate).date()
                if target_day > now_day:
                    print("Invalid Date!")
                    return None
                else:
                    df = df[df['trans_date_trans_time'].dt.date == target_day]
            elif tDate.count("/") == 1:
                target_month= pd.to_datetime(tDate,  format="%m/%Y").to_period("M")
                if target_month > now_month:
                    print("Invalid Date!")
                    return None
                else:
                    df = df[df['trans_date_trans_time'].dt.to_period("M") == target_month]
            elif len(tDate) == 4:
                target_year = int(tDate)
                if target_year > now_year:
                    print("Invalid Date!")
                    return None
                else:
                    df = df[df['trans_date_trans_time'].dt.year == target_year]
            else:
                raise Exception
        except:
            print("Invalid Date!")
            return None
    
    

    
    noisy_col_avg = do_noisy_col_avg(df, "amt", epsilon, rg=range(1, 25000, 10))

    if positive and noisy_col_avg < 0:
            noisy_col_avg = 0

    return noisy_col_avg
    # day = pd.to_datetime(target).to_period(p)
    # day_df = df[fraudTest['trans_date_trans_time'].dt.to_period(p)== day]

    # print(noisy_col_avg(day_df, "amt", epsilon, rg=range(1, 25000, 10)))

# print(f"True avg amt: {fraudTest['amt'].mean()}")
# print(f"Noisy avg amt: {noisy_col_avg(fraudTest, 'amt', 1, rg=range(1, 25000, 10))}")

print(do_noisy_tar_avg(fraudTest,1, tDate="2020"))
print(do_noisy_tar_avg(fraudTest,1, tDate="11/2020"))
print(do_noisy_tar_avg(fraudTest,1, tDate="2/11/2020"))
print(do_noisy_tar_avg(fraudTest,1, tDate="2/11/2020", tMerchant="fraud_Feil-Morar"))



