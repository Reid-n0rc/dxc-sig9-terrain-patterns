from model2 import *
# stock: the 30 m element in place of the 80 m inverted L
def stock_elements(el,b80=B80):
    """there is no leg, but the wires keep their places round the pole, which are set from the leg's bearing"""
    return [(k,element(k,el[k],b80)) for k in ["10","12","17","20","30","40"]]
def deck_nol(f, el, b80=B80):
    return write_deck("DXC Signature 9, stock 30m element",f,stock_elements(el,b80),b80)
