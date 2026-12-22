from views import *
import appliance_views as av

guard()
c("ChangeWindow", {"windowType": "FloorPlan"})
ceil = "КВ26 - Потолок (скрыть для 3D)"
switch([layers[k] for k in "VQTIJN"] + [ceil], True)
switch([layers[k] for k in "FRU"], False)
plan()
switch([layers[k] for k in "IJ"], False)
snap("reflected")
switch([layers[k] for k in "IJ"], True)
c("ChangeWindow", {"windowType": "3DModel"})
switch([layers["V"]], True)
switch([layers["Q"]], False)
projection("overview", (5.7, 3.7, 0.9), (5.8, -6, 29), 41)
projection("kitchen_top", (9.15, 2.15, 1.1), (9.15, 4.0, 11.4), 37)
switch([layers[k] for k in "TIJ"] + [ceil], False)
corner = ((10.47, 0.58, 1.25), (8.90, 2.71, 1.47), 69)


def show():
    projection("counter", (10.82, 2.14, 1.34), (7.48, 2.14, 1.48), 93)
    projection("cabinet_run", (10.73, 2.27, 1.3), (7.53, 2.444, 1.43), 81)
    projection("boiler_closed", *corner)
    switch([layers["V"]], False)
    projection("boiler_cart", *corner)
    switch([layers["V"]], True)
    projection("panel", (9.99, 0.3, 1.8), (9.38, 3.38, 1.52), 66)
    switch([layers["F"]], True)
    projection("boiler_open", *corner)
    projection("panel_open", (9.99, 0.3, 1.8), (9.38, 3.38, 1.52), 66)
    switch([layers["F"]], False)
    av.board(projection)
    av.views(projection, dry=True)
    projection("tea_run", (10.84, 1.87, 1.05), (8.67, 1.85, 1.85), 72)
    projection("kettle", (10.74, 0.89, 1.16), (9.28, 1.56, 1.45), 61)
    projection("brew", (10.72, 0.925, 1.04), (9.72, 1.43, 1.40), 60)
    projection("kitchen", (9.97, 1.15, 1.30), (8.58, 3.95, 1.45), 89)
    projection("window", (9.7, 0.42, 1.48), (9.6, 3.9, 1.5), 87)
    projection("appliances", (10.72, 2.19, 1.23), (8.62, 2.82, 1.49), 77)
    projection("hob_detail", (10.78, 1.25, 0.94), (9.50, 1.20, 1.55), 68)
    projection("wet_sink", (10.85, 2.365, 0.934), (10.17, 2.445, 1.49), 56)
    projection("wet_top", (10.86, 2.365, 0.904), (10.85, 2.366, 1.53), 59)
    projection("oak", (10.78, 1.93, 1.35), (8.72, 3.73, 1.42), 78)
    av.views(projection, meal=True)
    av.views(projection)


try:
    show()
finally:
    switch([layers["V"]], True)
    switch([layers[k] for k in "KFRUQITJN"] + [ceil], False)
    projection("kitchen_review", (10.75, 2.00, 1.165), (8.02, 2.56, 1.65), 80)
    print(c("SaveProject"))
