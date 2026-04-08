class Strategy:
    def __init__(self, handler):
        self.handler = handler

    def generate_signal(self):
        '''
        1  -> Buy
        -1 -> Sell
        0  -> Hold
        '''
        raise NotImplementedError