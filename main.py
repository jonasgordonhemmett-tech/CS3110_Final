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

# public_dates lets you control whether or not the dates in the data are public info 
def confirm_date(df, date, public_dates=True):
    try:
        date = pd.to_datetime(date).date()
    except:
        return None
    
    if not public_dates: return date
        
    start = df["trans_date_trans_time"].min().date()
    end  = df["trans_date_trans_time"].max().date()

    if date >= start and date <= end:
        return date
    else:
        return None

def confirm_merchant(df, merchant, public_merchants=True):
    if not public_merchants:
        return merchant

    if (df["merchant"] == merchant).any():
        return merchant
    else:
        return None

# positive makes sure values like amt are at least 0, this will create bias in some cases, but stops impossible values from being shown

# runQueries memoizes queries, saves budget and stops averaging attacks
def run_noisy_query(df, epsilon, col, fun, tDate={"first":None, "second":None}, tMerchants=[], positive=True, runQueries={}, groupCol=None):

    queryKey = col + fun + str(tDate)+ str(tMerchants) + str(groupCol)

    if queryKey in runQueries:
        print("this query has already been ran!")
        return runQueries[queryKey]
    else:
        runQueries[queryKey] = None

    if tDate["first"]:
        df = df[df["trans_date_trans_time"].dt.date >= tDate["first"]]

    if tDate["second"]:
        df = df[df["trans_date_trans_time"].dt.date <= tDate["second"]]

    if tMerchants:
        df = df[df["merchant"].isin(tMerchants)]


    match fun:
        case "avg":
            noisy_col_val = do_noisy_col_avg(df, col, epsilon, rg=range(1, 25000, 10))
        case "count":
            noisy_col_val = do_noisy_count(df, epsilon)
        case "max":
            noisy_col_val = do_noisy_col_max(df, "amt", epsilon)

    if positive and noisy_col_val < 0:
        noisy_col_val = 0

    runQueries[queryKey] = noisy_col_val

    return noisy_col_val
    # day = pd.to_datetime(target).to_period(p)
    # day_df = df[fraudTest['trans_date_trans_time'].dt.to_period(p)== day]

    # print(noisy_col_avg(day_df, "amt", epsilon, rg=range(1, 25000, 10)))

def do_queries(df, epsilon=1):
    # I used the walrus operator to check and assign budget at the same time
    while True:
        num_runs_choice = input("How many queries would you like to run: ")
        if num_runs_choice.isdigit() and ((num_runs_choice := int(num_runs_choice)) > 0):
            break
    
    epsilon_i = epsilon / num_runs_choice

    while num_runs_choice > 0:
        ops = ["merchant", "date", ""]
        histified  = False
        while True:
            group_choice = input(f"What would you like to groupby ({', '.join(ops) }blank for no groupby): ")
            if group_choice in ops:
                break

        if group_choice == "date":
            histified  = True
            ops = ["day", "week", "month", "year"]
            while True:
                group_choice = input(f"What would you like to groupby ({', '.join(ops) }): ")
                
                if group_choice in ops:
                    break
            # Turns choice into date type, then groups
            hist = df.groupby(df["trans_date_trans_time"].dt.to_period(group_choice[0].upper()))   
            
        elif group_choice:
            histified  = True
            hist = df.groupby(group_choice)


        tDate = {"first": None, "second": None}
        for d in tDate:
            while True:
                date_choice = input(f"Filter by {d} date (mm/dd/yy, blank to skip): ")
                if date_choice == "":
                    break
                date_choice = confirm_date(df, date_choice)

                if date_choice:
                    tDate[d] = date_choice
                    break
                else:
                    print("Invalid Date!")

        tMerchants = []
        while True:
            merchant_choice = input(f"Filter by merchant (add merchant name, blank to skip): ")
            if merchant_choice == "":
                break
            merchant_choice = confirm_merchant(df, merchant_choice)

            if merchant_choice:
                tMerchants.append(merchant_choice)
            else:
                print("Invalid merchant!")

        ops = ["amt", "is_fraud"]
        while True:
            col_choice = input(f"What column would you like to look at ({', '.join(ops)}): ")
            if col_choice in ops:
                break

        if col_choice == "amt":
            ops = ["avg", "max", "count"]
        elif col_choice == "is_fraud":
            ops = ["max", "count"]

        while True:
            fun_choice = input(f"What function would you like to use ({', '.join(ops)}): ")
            if fun_choice in ops:
                break

        num_runs_choice -= 1

        if histified:
            query = hist.apply(lambda x: run_noisy_query(x, epsilon_i, col_choice, fun_choice, tDate=tDate, groupCol=x.name))
        else:
            query = run_noisy_query(df, epsilon_i, col_choice, fun_choice, tDate=tDate)

        print("")
        print(query)
        print("")
        
        print(f"You have {num_runs_choice} remaining")

        ops = ["exit", ""]
        while True:
            exit_choice = input(f"What would you like to exit early({', '.join(ops) }blank to continue): ")
            if col_choice in ops:
                break

        if exit_choice == ops[0]:
            break

    print("You are out of queries")


# print(f"True avg amt: {fraudTest['amt'].mean()}")
# print(f"Noisy avg amt: {noisy_col_avg(fraudTest, 'amt', 1, rg=range(1, 25000, 10))}")

# print(do_noisy_tar_fun(fraudTest,1, "avg", tDate="2020"))
# print(do_noisy_tar_fun(fraudTest,1, "max", tDate="2020"))
# print(fraudTest[fraudTest["trans_date_trans_time"].dt.year == 2020]["amt"].max())
# print(do_noisy_tar_avg(fraudTest,1, "avg", tDate="11/2020"))
# print(do_noisy_tar_avg(fraudTest,1, "avg", tDate="2/11/2020"))
# print(do_noisy_tar_avg(fraudTest,1, "avg", tDate="2/11/2020", tMerchant="fraud_Feil-Morar"))
# do_queries(fraudTest)
# df = fraudTest
# first = confirm_date(fraudTest, "11/02/2022")
# print(first)
# tDate = {"first": first}
# print(df["trans_date_trans_time"].dt.date)
# print(df)
# df = df[df["trans_date_trans_time"].dt.date > tDate["first"]]
# print(df)
do_queries(fraudTest)
