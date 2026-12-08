from model2 import *
# variant: no 80m inv-L, stock 30m element in its place
def stock_elements(el):
    return [(k,elem_path(k,el[k])) for k in ["10","12","17","20","30"]]+[("40",path40(el["40"]))]
def deck_nol(f, el):
    return write_deck("Sig9 NO 80m L, stock 30m el",f,stock_elements(el))
