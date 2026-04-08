from backtester.data.loader import load_data

class DataHandler:
    def __init__(self, df):
        self.df = df.copy()
        self.idx = 0

    def has_next(self):
        return self.idx < len(self.df)

    def get_next_bar(self):
        if not self.has_next():
            raise StopIteration
        
        bar = self.df.iloc[self.idx]
        self.idx += 1
        return bar

    def get_current_time(self):
        if self.idx == 0:
            return None
        return self.df.index[self.idx - 1]
    
    def get_latest_bar_value(self, column):
        if self.idx == 0:
            return None
        return self.df.iloc[self.idx - 1][column]
    
if __name__ == '__main__':

    ticker = 'AAPL'
    start_d = '2020-01-01'
    end_d = '2025-01-01'
    df = load_data(ticker, start_date=start_d, end_date=end_d)
    handler = DataHandler(df)

    while handler.has_next():
        handler.get_next_bar()
        print(
            handler.get_current_time(),
            handler.get_latest_bar_value("Close")
        )