import pandas as pd

def create_Fasttext_Dataset(suspicious_csv, benign_csv):
    '''
    This function will take in the supsicious csv data and benign data to format
    a text file to be used by Fasttext.
    '''
    # read
    df1 = pd.read_csv(suspicious_csv)
    df2 = pd.read_csv(benign_csv)

    # write
    with open("data/fasttextData.txt", "w", encoding="utf-8") as f:
        for _, row in df1.iterrows():
            f.write('__label__malicious ' + row['url'] + "\n")
        
        for _, row in df2.iterrows():
            f.write('__label__clean ' + row['url'] + "\n")

if __name__ == "__main__":
    suspicious_data = input('Enter the path to suspicious data')
    benign_data = input('Enter the path to benign data')
    create_Fasttext_Dataset(suspicious_data, benign_data)