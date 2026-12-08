from model2 import *
# stock: the 30 m element in place of the 80 m inverted L
def stock_elements(el):
    return [(k,element(k,el[k])) for k in ["10","12","17","20","30","40"]]
def deck_nol(f, el):
    return write_deck("DXC Signature 9, stock 30m element",f,stock_elements(el))
