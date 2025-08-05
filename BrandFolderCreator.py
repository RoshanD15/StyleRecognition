import os

# -- Your top 50 brands (update this as needed) --
brand_list = [
    "Nike", "adidas", "Supreme", "Off-White", "Gucci", "Louis Vuitton", "Balenciaga",
    "Prada", "Chanel", "Dior", "Versace", "BAPE", "Stone Island", "Comme des Garçons",
    "Burberry", "Saint Laurent", "Fear of God", "Heron Preston", "Raf Simons", "Rick Owens",
    "Alexander McQueen", "Palm Angels", "Yeezy", "Vetements", "The North Face", "Patagonia",
    "Moncler", "Arc'teryx", "Tommy Hilfiger", "Calvin Klein", "Gosha Rubchinskiy", "Undercover",
    "Celine", "Aimé Leon Dore", "Maison Margiela", "Carhartt WIP", "Stüssy", "New Balance",
    "Converse", "Reebok", "Helmut Lang", "AMIRI", "Levi’s", "Uniqlo", "Fear of God ESSENTIALS",
    "Acne Studios", "Thom Browne", "Alyx", "Kenzo", "Vans", "Vivienne Westwood", "Bottega Veneta",
    "Roots", "Brandy Melville", "miu miu", "Ed Hardy", "Tornado Mart", "New Rock", "Yves Saint Laurent"
]

# -- Get the path of the directory containing this script --
current_dir = os.path.dirname(os.path.abspath(__file__))

existing_folders = set(os.listdir(current_dir))
created = 0

for brand in brand_list:
    if brand not in existing_folders:
        os.makedirs(os.path.join(current_dir, brand))
        print(f"Created: {brand}")
        created += 1
    else:
        print(f"Already exists: {brand}")

print(f"\nDone! Created {created} new folders.")