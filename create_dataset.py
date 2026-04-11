import pandas as pd
import random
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
        str_in = input('Do you want to add randomized http/https to benign data Y/N: ')
        for _, row in df1.iterrows():
            if str_in == 'Y':
                f.write('__label__malicious ' + row['url'] + "\n")
            else:
                row['url'] = row['url'].replace('https://', '')
                row['url'] = row['url'].replace('http://', '')
                f.write('__label__malicious ' + row['url'] + "\n")
        
        for _, row in df2.iterrows():
            
            if str_in == 'Y':
                # need to randomly add http/https to match suspicous data
                # so the model does not focus on this part of the url
                randint = random.randint(0, 100)
                if randint > 80:
                    f.write('__label__clean ' + 'http://' + row['url'] + "\n")
                else:
                    f.write('__label__clean ' + 'https://' + row['url'] + "\n")
            else:
                f.write('__label__clean ' + row['url'] + "\n")


if __name__ == "__main__":
    suspicious_data = input('Enter the path to suspicious data: ')
    benign_data = input('Enter the path to benign data: ')
    create_Fasttext_Dataset(suspicious_data, benign_data)