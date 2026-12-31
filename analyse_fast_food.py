"""Analyse du QSR 50 aux États-Unis, données 2023. Python 3.10+, pandas et matplotlib.
Source, tableau des pages 4 et 5 du PDF du rapport QSR 2024 :
https://www.qsrmagazine.com/wp-content/uploads/2020/03/QSR_2024_QSR50_REPORT.pdf
Les ventes concernent tout le réseau américain de chaque marque, franchises comprises.
Les moyennes publiées peuvent différer des ventes divisées par l'effectif de fin d'année.
"""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

# 1. Lire les données et vérifier les totaux avant de tracer les graphiques.
base = Path(__file__).resolve().parent
df = pd.read_csv(base / "qsr50_usa_2023.csv").set_index("enseigne")
sortie = base / "graphiques_fast_food"
sortie.mkdir(exist_ok=True)
assert len(df) == 50 and df.index.is_unique and not df.isna().any().any()
assert df.rang.tolist() == list(range(1, 51)) and df.ventes_M_USD.is_monotonic_decreasing
assert (df.franchises_licences + df.en_propre == df.restaurants).all()

# Les ventes passent de millions à milliards et la moyenne de milliers à millions.
df["ventes"] = df.ventes_M_USD / 1000
df["moyenne"] = df.moyenne_k_USD / 1000
df["part_franchise"] = 100 * df.franchises_licences / df.restaurants
variation = df.variation_2022_2023
focus = df.loc[["McDonald's", "Burger King", "Pizza Hut", "KFC", "Papa Johns"]]
print("Enseignes :", len(df), " | Restaurants :", df.restaurants.sum())
print("Ventes des 50 réseaux (milliards USD) :", round(df.ventes.sum(), 3))
print("Variation nette des restaurants :", variation.sum())
print(focus[["rang", "ventes", "restaurants", "moyenne"]])
print("Corrélations de Pearson :")
print(df[["ventes","restaurants","moyenne","part_franchise"]].corr().round(2))

# 2. Mise en page commune au format 16:9. Les titres décrivent le fichier 2023.
nuit, bleu, vert, orange, gris = "#12243D","#305DA8","#00796E","#CE482C","#465F75"
couleurs = {"McDonald's":"#F2AD0D", "Burger King":"#D85A12", "Pizza Hut":"#921936",
            "KFC":"#E32636", "Papa Johns":"#007451", "Starbucks":"#00754A"}
plt.rcParams.update({"font.size":15, "font.family":"DejaVu Sans", "text.color":nuit,
                     "xtick.color":gris, "ytick.color":nuit, "axes.labelcolor":gris,
                     "axes.spines.top":False, "axes.spines.bottom":False,
                     "axes.spines.left":False, "axes.spines.right":False})

def nombre(x, dec=0):
    return f"{x:,.{dec}f}".replace(",", " ").replace(".", ",")

def marque(nom):
    return nom + (" *" if df.loc[nom,"estimation_signalee"] != "-" else "")

def page(numero, titre, sous_titre, cadre=(.22,.135,.73,.63)):
    fig = plt.figure(figsize=(16,9), facecolor="white")
    fig.text(.045,.925, f"RESTAURATION RAPIDE     /     ÉTATS-UNIS      2023                                      QSR 50     •     {numero:02}",
             color=vert, weight="bold", size=14)
    fig.text(.045,.842,titre,weight="bold",size=29)
    fig.text(.045,.784,sous_titre,size=17,color=gris)
    fig.text(.045,.038,"Source : QSR 50, édition 2024, p. 4–5 du PDF     •     * Estimation signalée par QSR ou Datassential",
             size=12,color=gris)
    ax = fig.add_axes(cadre)
    ax.tick_params(length=0, pad=10)
    return ax

def sauver(nom):
    plt.savefig(sortie / (nom + ".png"), dpi=120)
    plt.close()
    print(nom + ".png")

def classement(serie, fichier, titre, unite, dec=0):
    s = serie.sort_values()
    ax = page(int(fichier[:2]), titre, unite)
    ax.barh(range(len(s)), s, height=.58, color=[couleurs.get(n,bleu) for n in s.index])
    ax.set_yticks(range(len(s)), [marque(n) for n in s.index])
    ax.set_xlim(0,s.max()*1.19)
    ax.set_xticks([])
    for i,v in enumerate(s):
        ax.text(v+.014*s.max(),i,nombre(v,dec),va="center",weight="bold")
    sauver(fichier)

# 3. Trois classements pour distinguer taille du réseau, ventes et moyenne.
classement(df.ventes.head(10),"01_ventes","McDonald’s réalise presque deux fois les ventes de Starbucks",
           "Les dix premières enseignes du classement américain, en milliards de dollars",2)
classement(df.restaurants.nlargest(10),"02_reseaux","Subway dispose du réseau le plus étendu",
           "Nombre de restaurants aux États-Unis à la fin de 2023, tous modes d’exploitation confondus")
classement(df.moyenne.nlargest(8),"03_moyennes","Chick-fil-A arrive en tête des ventes par restaurant",
           "Ventes annuelles moyennes publiées par QSR, en millions de dollars par établissement",2)

# 4. Le dénominateur est le total des 50 enseignes, pas le marché américain entier.
def anneau(numero, fichier, titre, sous_titre, valeurs, libelles, centre, detail, palette):
    ax = page(numero,titre,sous_titre,(.04,.115,.46,.63))
    ax.pie(valeurs, startangle=90, counterclock=False, colors=palette,
           wedgeprops={"width":.30,"edgecolor":"white","linewidth":4})
    ax.text(0,.055,centre,ha="center",weight="bold",size=31)
    ax.text(0,-.15,detail,ha="center",color=gris,size=15)
    for i,(v,texte,c) in enumerate(zip(valeurs,libelles,palette)):
        y=.565-i*.137
        plt.gcf().text(.535,y,"●",color=c,size=24)
        plt.gcf().text(.57,y,texte,size=18)
        plt.gcf().text(.935,y,nombre(100*v/sum(valeurs),2)+" %",size=19,weight="bold",ha="right")
    sauver(fichier)

anneau(4,"04_concentration","Dix enseignes concentrent 63,6 % des ventes du classement",
       "Part des ventes cumulées des 50 réseaux américains, par groupe de rangs",
       [df.ventes.iloc[:3].sum(),df.ventes.iloc[3:10].sum(),df.ventes.iloc[10:].sum()],
       ["Rangs 1 à 3","Rangs 4 à 10","Rangs 11 à 50"],nombre(df.ventes.sum(),1),
       "milliards USD",[vert,bleu,"#9DB4CD"])
anneau(5,"05_exploitation","Plus de 80 % des sites sont franchisés ou sous licence",
       "Mode d’exploitation des établissements des 50 enseignes en fin d’année",
       [df.franchises_licences.sum(),df.en_propre.sum()],["Franchise ou licence","Gestion directe"],
       nombre(df.restaurants.sum()),"restaurants",[vert,"#E4AA44"])

# 5. Comparer cinq enseignes connues.
classement(focus.moyenne,"06_cinq_marques","KFC devance Pizza Hut en ventes par restaurant",
           "Sélection de cinq enseignes. Moyenne annuelle par établissement, en millions de dollars",3)
ax = page(7,"La franchise prédomine dans les cinq réseaux",
          "Part des restaurants franchisés ou sous licence. Le reste du réseau est exploité en propre.")
s = focus.part_franchise.sort_values()
ax.barh(range(5),[100]*5,color="#DDE6ED",height=.51)
ax.barh(range(5),s,color=vert,height=.51)
ax.set_yticks(range(5),[marque(n) for n in s.index])
ax.set_xticks([])
ax.set_xlim(0,116)
for i,v in enumerate(s):
    ax.text(102,i,nombre(v,1)+" %",va="center",weight="bold")
sauver("07_franchise")

# 6. Hausses et baisses nettes du nombre de restaurants.
s = pd.concat([variation.nsmallest(4),variation.nlargest(4)]).sort_values()
ax = page(8,"Starbucks gagne 473 restaurants et Subway en perd 443",
          "Les quatre plus fortes hausses et baisses nettes entre fin 2022 et fin 2023",
          (.21,.13,.75,.60))
ax.axvline(0,color=gris,lw=1)
ax.barh(range(len(s)),s,color=[vert if v>0 else orange for v in s],height=.58)
ax.set_yticks(range(len(s)),[marque(n) for n in s.index])
ax.set_xticks([])
ax.set_xlim(-580,580)
for i,v in enumerate(s):
    ax.text(v+(-13 if v>0 else 13),i,f"{v:+}",ha="left" if v<0 else "right",va="center",
            weight="bold",color="white") if abs(v)>150 else ax.text(v-12,i,str(v),va="center",ha="right",weight="bold")
sauver("08_variation")

# 7. Nuage de points et distribution des ventes.
ax = page(9,"Subway a plus de restaurants, McDonald’s vend davantage",
          "Chaque point représente une enseigne. Ventes du réseau en milliards de dollars.",
          (.11,.20,.82,.51))
ax.grid(alpha=.2)
ax.set_axisbelow(True)
ax.scatter(df.restaurants,df.ventes,s=95,color="#89A7C6",edgecolor="white")
for nom,dx,dy in [("McDonald's",12,-5),("Starbucks",12,3),("Subway",-95,12),
                  ("Chick-fil-A",12,5),("Taco Bell",15,9)]:
    ligne = df.loc[nom]
    ax.scatter(ligne.restaurants,ligne.ventes,s=155,color=couleurs.get(nom,bleu))
    ax.annotate(marque(nom),(ligne.restaurants,ligne.ventes),xytext=(dx,dy),
                textcoords="offset points",weight="bold",fontsize=14)
ax.set(xlim=(0,21800),ylim=(0,58),xlabel="Nombre de restaurants")
ax.xaxis.set_major_formatter(FuncFormatter(lambda v,pos:nombre(v)))
sauver("09_reseau_ventes")

ax = page(10,"La moitié des enseignes dépasse 3,17 milliards de dollars",
          "Répartition des 50 enseignes selon leurs ventes annuelles aux États-Unis",
          (.095,.19,.85,.52))
effectifs, bornes, barres = ax.hist(df.ventes,bins=range(0,56,5),color=bleu,rwidth=.90)
barres[0].set_color(vert)
ax.set_xticks(list(bornes))
ax.set_yticks([])
ax.set_xlabel("Ventes en milliards de dollars")
ax.set_ylim(0,max(effectifs)*1.15)
for b,n in zip(barres,effectifs):
    if n:
        ax.text(b.get_x()+b.get_width()/2,n+.6,int(n),ha="center",weight="bold")
sauver("10_distribution")

# 8. Comparaison des réseaux de pizza et matrice de corrélation.
pizza = df.loc[["Domino's","Pizza Hut","Papa Johns","Little Caesars","Marco's Pizza","Papa Murphy's"]]
classement(pizza.ventes,"11_pizzas","Domino’s domine les ventes des six chaînes de pizza",
           "Ventes des réseaux américains de la sélection, en milliards de dollars",2)
c = df[["ventes","restaurants","moyenne","part_franchise"]].corr()
ax = page(12,"Comment les indicateurs varient-ils ensemble ?",
          "Corrélations de Pearson sur 50 enseignes. Une corrélation ne prouve pas un lien de cause à effet.",
          (.25,.21,.59,.50))
im = ax.imshow(c,cmap="RdBu",vmin=-1,vmax=1,aspect="auto")
noms = ["Ventes totales","Restaurants","Ventes par site","Part franchisée¹"]
ax.set_xticks(range(4),noms,fontsize=13)
ax.set_yticks(range(4),noms)
for i in range(4):
    for j in range(4):
        v = c.iloc[i,j]
        ax.text(j,i,nombre(v,2),ha="center",va="center",weight="bold",
                color="white" if abs(v)>.55 else nuit,size=19)
plt.gcf().colorbar(im,cax=plt.gcf().add_axes([.87,.21,.015,.50]))
plt.gcf().text(.25,.105,"¹ Inclut les restaurants sous licence.",color=gris,size=13)
sauver("12_correlations")

# 9. Résumer la variation des effectifs sans confondre ouvertures nettes et ventes.
ax = page(13, "38 enseignes sur 50 ont agrandi leur réseau",
          "Évolution du nombre de restaurants aux États-Unis entre fin 2022 et fin 2023",
          (.06,.11,.49,.63))
effectifs = [(variation > 0).sum(), (variation < 0).sum()]
ax.pie(effectifs, startangle=90, colors=[vert,orange], autopct="%.0f %%",
       textprops={"color":"white","weight":"bold","size":23},
       wedgeprops={"edgecolor":"white","linewidth":4})
for i,(libelle,c) in enumerate([("Enseignes en expansion",vert),("Enseignes en recul",orange)]):
    plt.gcf().text(.60,.565-i*.22,str(effectifs[i]),weight="bold",size=32,color=c)
    plt.gcf().text(.60,.507-i*.22,libelle,size=18)
sauver("13_expansion")
print("Graphiques enregistrés dans",sortie)
