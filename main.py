# Functions from homework assignments (including new ones created for this assignment)
from funHW import *
from time import sleep
import json

# Uses the sleep function for dramatic
DRAMTIC_EFFECT_PAUSE_SHORT = 0.1
DRAMTIC_EFFECT_PAUSE_LONG = DRAMTIC_EFFECT_PAUSE_SHORT * 2.5


# Adds dots after text, for loading screens
def text_load(text, dots=3):
    print(text, end="")

    while dots > 0:
        sleep(DRAMTIC_EFFECT_PAUSE_LONG)
        # Walrus operator ':=' assigns and checks in the same line, pretty neat
        # if (dots := dots - 1) Decrements the dots counter by 1 then  checks if it is greater than 0
        print(".", end=("" if (dots := dots - 1) else "\n"), flush=True)
    sleep(DRAMTIC_EFFECT_PAUSE_SHORT)

# Loads dataset from csv
def load_csv(target):
    text_load(f"Loading dataset {target}")
    try:
        if target in ("fraudTrain", "fraudTest"):
            df = pd.read_csv(f"data/large/{target}.csv", low_memory=False)
            df['trans_date_trans_time'] = pd.to_datetime(df['trans_date_trans_time'])
        elif target == "fraudAll":
            df = pd.concat([load_csv("fraudTrain"), load_csv("fraudTest")], axis=0)
        else:
            raise Exception
    except:
        print(f"Invalid dataset: {target}!")
    else:
        return df

# Loads parameters from json file

def loadParams(path="params.json"):
    with open(path, "r", encoding="utf-8") as file:
        params = json.load(file)
    return params
# Functions from HW assignments


# public_dates lets you control whether or not the dates in the data are public info 
def confirm_date(df, date, public_dates=True, min_date=None):
    try:
        date = pd.to_datetime(date).date()
    except:
        return None

    if min_date and date < min_date:
        return None
    
    if not public_dates: 
        return date
        
    start = df["trans_date_trans_time"].min().date()
    end  = df["trans_date_trans_time"].max().date()

    if date >= start and date <= end:
        return date
    
    return None

def confirm_merchant(df, merchant, public_merchants=True):
    if not public_merchants:
        return merchant

    if (df["merchant"] == merchant).any():
        return merchant
    else:
        return None

# positive makes sure values like amt are at least 0, this will create bias in some cases, but stops impossible values from being shown
def post_process(val, positive, doRound):
    # Post processing steps
    if positive and val < 0:
        val = 0
    elif doRound:
        val = round(val)
    return val

# runQueries memoizes queries, saves compute power and stops averaging attacks
# tDate =  {"first":stardDate, "second":endDate}
# tMerchants = [merchant1, ..., merchantn] 
def do_noisy_query(df, epsilon, col, fun, tDate=None, tMerchants=None, runQueries={}, groupCol=None):

    # Memoization key
    queryKey = col + fun + str(tDate)+ str(tMerchants) + str(groupCol)

    if queryKey in runQueries:
        return runQueries[queryKey]


    if tDate:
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
            noisy_col_val = do_noisy_col_count(df, col, epsilon)
        case "max":
            noisy_col_val = do_noisy_col_max(df, col, epsilon)
        case "len":
            noisy_col_val = do_noisy_len(df, epsilon)


    # noisy_col_val = post_process(noisy_col_val, positive=positive, doRound=doRound)
    
    runQueries[queryKey] = noisy_col_val

    return noisy_col_val
    # day = pd.to_datetime(target).to_period(p)
    # day_df = df[fraudTest['trans_date_trans_time'].dt.to_period(p)== day]

    # print(noisy_col_avg(day_df, "amt", epsilon, rg=range(1, 25000, 10)))

def query_menu(df, epsilon=1, public_merchants=True, public_dates=True):
    doRound = False
    positive = True

    while True:
        num_runs_choice = input("How many queries would you like to run: ")
        if num_runs_choice.isdigit() and ((num_runs_choice := int(num_runs_choice)) > 0):
            break
    
    epsilon_i = epsilon / num_runs_choice

    sleep(DRAMTIC_EFFECT_PAUSE_SHORT)
    ops =[""]
    while num_runs_choice > 0:
        allowGroup = public_dates or public_merchants

        if public_merchants:
            ops.insert(0, "merchant")
        if public_dates:
            ops.insert(1, "dates")
        # ops = ["merchant", "date", ""]
        histified  = False
        
        sleep(DRAMTIC_EFFECT_PAUSE_SHORT)
        while allowGroup:
            group_choice = input(f"What would you like to groupby ({', '.join(ops) }blank for no groupby): ")
            if group_choice in ops:
                break
        
        if group_choice == "date":
            histified  = True
            ops = ["day", "week", "month", "year"]
            sleep(DRAMTIC_EFFECT_PAUSE_SHORT)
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
            sleep(DRAMTIC_EFFECT_PAUSE_SHORT)
            while True:
                date_choice = input(f"Filter by {d} date (mm/dd/yy, blank to skip): ")
                if date_choice == "":
                    break
                # Passes in 1st date to make sure 1st <= 2nd date
                date_choice = confirm_date(df, date_choice, min_date=tDate["first"], public_dates=public_dates)

                if date_choice:
                    tDate[d] = date_choice
                    break
                else:
                    print("Invalid Date!")

        tMerchants = []
        sleep(DRAMTIC_EFFECT_PAUSE_SHORT)
        while True:
            merchant_choice = input(f"Filter by merchant (add merchant name, blank to {'continue' if len(tMerchants) else 'skip'}): ")
            if merchant_choice == "":
                break
            merchant_choice = confirm_merchant(df, merchant_choice, public_merchants=public_merchants)

            if merchant_choice:
                tMerchants.append(merchant_choice)
            else:
                print("Invalid merchant!")

        ops = ["amt", "is_fraud"]
        sleep(DRAMTIC_EFFECT_PAUSE_SHORT)
        while True:
            col_choice = input(f"What column would you like to look at ({', '.join(ops)}): ")
            if col_choice in ops:
                break

        if col_choice == "amt":
            # len is called numTransactions so it's easier to understand
            ops = ["avg", "max", "numTransactions"]
        elif col_choice == "is_fraud":
            ops = ["avg", "count"]

        sleep(DRAMTIC_EFFECT_PAUSE_SHORT)
        while True:
            fun_choice = input(f"What function would you like to use ({', '.join(ops)}): ")
            if fun_choice in ops:
                break

        # Converts back to calling it len
        if fun_choice == "numTransactions":
            fun_choice = "len"

        # 
        if (col_choice == "amt" and fun_choice == "len") or (col_choice == "is_fraud" and fun_choice == "count"):
            doRound = True
        num_runs_choice -= 1
        print("")

        sleep(DRAMTIC_EFFECT_PAUSE_SHORT)
        # if histified:
        #     query = hist.apply(lambda x: post_process(do_noisy_query(x, epsilon_i, col_choice, fun_choice, tDate=tDate, groupCol=x.name, tMerchants=tMerchants), positive = positive, doRound=doRound))
        #     print("Query result:")
        # else:
        #     query = do_noisy_query(df, epsilon_i, col_choice, fun_choice, tDate=tDate, tMerchants=tMerchants)
        #     query = post_process(query, positive=positive, doRound=doRound)
        #     print("Query result: ", end="")
        try:
            if histified:
                query = hist.apply(lambda x: post_process(do_noisy_query(x, epsilon_i, col_choice, fun_choice, tDate=tDate, groupCol=x.name, tMerchants=tMerchants), positive = positive, doRound=doRound))
                print("Query result:")
            else:
                query = do_noisy_query(df, epsilon_i, col_choice, fun_choice, tDate=tDate, tMerchants=tMerchants)
                query = post_process(query, positive=positive, doRound=doRound)
                print("Query result: ", end="")
                
            sleep(DRAMTIC_EFFECT_PAUSE_SHORT)
        except:
            print("An error has occured, your query could not be completed!")
        else:
            print(query)
            print("")

        if num_runs_choice > 0:
            sleep(DRAMTIC_EFFECT_PAUSE_SHORT)

            print(f"You have {num_runs_choice} quer{'y' if num_runs_choice == 1 else 'ies'} remaining")

            ops = ["exit", ""]
            sleep(DRAMTIC_EFFECT_PAUSE_SHORT)
            while True:
                exit_choice = input(f"What would you like to exit early ({', '.join(ops) }blank to continue): ")
                if exit_choice in ops:
                    break

            if exit_choice == ops[0]:
                break

    if num_runs_choice <= 0:
        print("You are out of queries")

    sleep(DRAMTIC_EFFECT_PAUSE_SHORT)
    print("Goodbye!")

if __name__ == "__main__":
    print("--- differentially Private Fraud Prevention Tool --- ")
    sleep(DRAMTIC_EFFECT_PAUSE_LONG)
    print()
    params = loadParams()
    df = load_csv(params["data_set"])
    if df is None: exit()
    print()

    sleep(DRAMTIC_EFFECT_PAUSE_SHORT)
    query_menu(df, epsilon=params["epsilon"], public_dates=params["public_dates"], public_merchants=params["public_merchants"])
