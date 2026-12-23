# Water pumping | Throttling versus variable speed

How much electricity could a variable-speed drive save while delivering the same water flow?

![Interactive pump comparison](preview.png)

## Example study

For 18 m³/h through 150 m of 65 mm bore pipe with 8 m static lift, the system requires 14.04 m of head. The illustrative full-speed pump develops 29.52 m at that flow. A valve dissipates the extra 15.48 m. Reducing speed to 75.5% meets the same duty without that additional loss.

At 3,000 operating hours and £0.25/kWh the model estimates 2.06 kW throttled versus 1.02 kW with speed control. The difference is about 3,124 kWh or £781 annually. Move the flow slider towards maximum capacity. Savings can turn negative because the drive itself consumes power.

## Method and limits

- Water density is 998 kg/m³ and viscosity is 0.001 Pa s. Absolute roughness is 0.045 mm. The fixed minor loss coefficient is 4, excluding the throttling valve.
- System head is static lift plus (fL/D + K)v²/(2g). The Darcy factor uses 64/Re below 2300 and Haaland above 4000 with linear interpolation between the endpoints.
- The synthetic pump head in metres is 36s² − 0.02Q² for speed fraction s and flow Q in m³/h. The code solves for the minimum speed meeting the requested duty and uses bisection to find the maximum available flow.
- Electrical input is ρgQH divided by combined pump and motor efficiency (70%), using Q in m³/s. The variable-speed case includes 96% drive efficiency. Annual savings use a constant duty and tariff.
- Each sweep row represents an alternative full year at one flow. Do not sum rows.

These are hypothetical operating costs. Actual selection requires measured curves, efficiency maps, motor speed limits, cavitation checks and installed costs. To adapt the project to pump lab results, fit the reference head curve to measured water data and compare predictions against a separate speed run.

## Run locally

Use Python 3.10 or newer with a desktop GUI. Open a terminal in this folder on Windows and run

```powershell
py -m pip install -r requirements.txt
py app.py
```

In PyCharm, install Matplotlib in the project interpreter and run app.py. If the plot appears static, run the commands in a terminal with a GUI backend. On macOS or Linux use python3 in place of py.

Drag the sliders to recalculate. Export sweep CSV writes sensitivity.csv beside the script and replaces any previous export. The included example.csv contains the default sweep.

## Verification

Run `py -m unittest -v` to check the equations in model.py. Run `py app.py --preview` to regenerate the dashboard image and export the default sweep. The tests check mathematical behaviour. No laboratory dataset has been used for validation.
