import fasttext
from sklearn.model_selection import train_test_split

def split_data(data, test_size):
    '''
    Split data into train and test for x/y
    data - PD data frame
    test_size - percent of data to be allocated to train (0-1)
    return dict [string -> string]
    '''
    # split
    train_lines, test_lines = train_test_split(
        data,
        test_size= test_size,
        random_state=42,
        shuffle=True
    )
    train_test_data = {
        'train_lines' : 'data/traintest_data.txt',
        'test_lines' :  'data/test_data.txt',
    }

    write_lines(train_lines, train_test_data['train_lines'])
    write_lines(test_lines, train_test_data['test_lines'])

    return train_test_data

def write_lines(data, path):
    with open(path, "w", encoding="utf-8") as f:
        for line in data:
            f.write(line)

def train(data):
    model = fasttext.train_supervised(
        input = data,
        epoch = 1,
        lr = 0.5,
        wordNgrams = 2,
        verbose = 0
    )
    return model
    
def test(model, data):
    result = model.test(data)
    print(result)
    print(f"Precision: {result[1]:.3f}")
    print(f"Recall:    {result[2]:.3f}")
    # add custom f1 score calc?

if __name__ == '__main__':
    data_path = input('Enter path to data set: ')
    with open(data_path, 'r') as f:
        data = f.readlines()
    train_test_data = split_data(data, 0.2)
    model = train(train_test_data['train_lines'])
    test(model, train_test_data['test_lines'])
    save_model = input('Do you want to save the model? Y/N: ')
    if save_model == 'Y':
        model.save_model('data/fasttext_model.ftz')