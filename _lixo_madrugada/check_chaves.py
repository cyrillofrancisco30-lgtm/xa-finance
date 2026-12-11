from ponte_v10 import carregar_chaves
ch=carregar_chaves()
print('len',len(ch))
for i,x in enumerate(ch):
    print(i,type(x),str(x)[:80])
