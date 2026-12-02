from header import *
from datetime import date

# Functions from HW assignments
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
    return r[idx]   


# def do_noisy_col_max(df, cols, epsilon):
#     def score(option):
#         return len(df[df[cols] == option])
#     def report_noisy_max(R, score, sensitivity, epsilon):
#     scores = [score(r) for r in R]
#     noisy_scores = [laplace_mech(s, sensitivity=sensitivity, epsilon=epsilon) for s in scores]

#     max_idx = np.argmax(noisy_scores)
#     return R[max_idx]

# New functions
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

def do_noisy_col_max(df, cols, epsilon):
    noisy_max = max_of_col(df, cols, epsilon)
    return noisy_max

def confirm_date(date):
    try:
        date = pd.to_datetime(date).date()
    except:
        return None
    else:
        return date < pd.Timestamp.now()
def do_noisy_tar_fun(df, epsilon, fun, tDate={"fst":None, "snd":None}, tMerchants=[], positive=True):
    if tMerchants:
        df = df[df["merchant"].isin(tMerchants)]


    now = pd.Timestamp.now()
    now_day = now.date()
    now_month = now.to_period("M")
    now_year = now.year
    if not tDate == "":
        try:
            if tDate.count("/") == 2:
                # target_day= 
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
    
    match fun:
        case "avg":
            noisy_col_val = do_noisy_col_avg(df, "amt", epsilon, rg=range(1, 25000, 10))
        case "count":
            noisy_col_val = do_noisy_count(df, epsilon)
        case "max":
            noisy_col_val = do_noisy_col_max(df, "amt", epsilon)

    if positive and noisy_col_val < 0:
        noisy_col_val = 0

    return noisy_col_val
    # day = pd.to_datetime(target).to_period(p)
    # day_df = df[fraudTest['trans_date_trans_time'].dt.to_period(p)== day]

    # print(noisy_col_avg(day_df, "amt", epsilon, rg=range(1, 25000, 10)))

def do_queries(df, epsilon=1):
    # n.isdigit() and (n := int(n)) > 0:
    #     pass
    
    epsilon_i = epsilon / num_queries

    # merchant and date depend on data
    while num_queries > 0:
        date_choice = input("What date would you like to use (yyyy, mm/yyyy, mm/dd/yyyy, blank for all): ")
        merchant_choice = input("What merchant would you like to use (merchant name, blank for all merchants): ")

        ops = ("avg", "count", "max")
        fun_choice = ""
        while fun_choice not in ops:
            fun_choice = input(f"What function would you like to use? {ops}: ")

        val = do_noisy_tar_fun(df, epsilon_i, fun_choice, tDate=date_choice, tMerchant=merchant_choice)


        if val is not None:
            print(val)
            num_queries -= 1

# print(f"True avg amt: {fraudTest['amt'].mean()}")
# print(f"Noisy avg amt: {noisy_col_avg(fraudTest, 'amt', 1, rg=range(1, 25000, 10))}")

# print(do_noisy_tar_fun(fraudTest,1, "avg", tDate="2020"))
# print(do_noisy_tar_fun(fraudTest,1, "max", tDate="2020"))
# print(fraudTest[fraudTest["trans_date_trans_time"].dt.year == 2020]["amt"].max())
# print(do_noisy_tar_avg(fraudTest,1, "avg", tDate="11/2020"))
# print(do_noisy_tar_avg(fraudTest,1, "avg", tDate="2/11/2020"))
# print(do_noisy_tar_avg(fraudTest,1, "avg", tDate="2/11/2020", tMerchant="fraud_Feil-Morar"))
# do_queries(fraudTest)
print(confirm_date("11/02/2003"))
print(confirm_date("11/02/2030"))

