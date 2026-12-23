from model import compare, system, pump

TITLE = "Pump energy comparison"
PARAMS = [
    ("target", "Flow (m³/h)", 2, 40, 18, .5),
    ("diameter", "Bore (mm)", 30, 150, 65, 1),
    ("length", "Pipe length (m)", 10, 500, 150, 5),
    ("lift", "Static lift (m)", 0, 30, 8, .5),
    ("hours", "Hours per year", 100, 8700, 3000, 100),
    ("tariff", "Tariff (£/kWh)", .05, .6, .25, .01),
]


def calculate(p, a, b):
    result = compare(**p)
    pipe = {key: p[key] for key in ('diameter', 'length', 'lift')}
    q = p['target']
    speed = result['speed']
    xs = [i/5 for i in range(213)]
    a.plot(xs, [system(x, **pipe) for x in xs], label='System')
    for s, label in [(1, 'Full speed'), (speed, 'Variable speed')]:
        a.plot(xs, [pump(x, s) for x in xs], label=label)
    a.plot([q, q], [result['head'], result['full']], 'o--', color='#933771',
           label='Valve head loss')
    a.set(xlim=(0, 43), ylim=(0, 40), title='Head and flow',
          xlabel='Water flow (m³/h)', ylabel='Head (m)')
    a.legend(loc='upper right')
    rows = []
    for x in xs[1:]:
        try:
            sample = compare(**dict(p, target=x))
        except ValueError:
            break
        rows.append((x, sample['speed'], sample['valve_kw'], sample['drive_kw'], sample['saving']))
    b.plot([row[0] for row in rows], [row[-1] for row in rows])
    b.axhline(0, color='#93a2af', lw=1)
    b.scatter(q, result['saving'], color='#d34a30', zorder=3)
    b.set(title='Annual savings at each duty point', xlabel='Required flow (m³/h)',
          ylabel='Savings (£/year)')
    headline = "{speed:.1%} speed     /     {kwh:,.0f} kWh saved per year     /     £{saving:,.0f} per year".format(**result)
    detail = "Water head {head:.2f} m      Throttled input {valve_kw:.2f} kW      Variable-speed input {drive_kw:.2f} kW".format(**result)
    return headline, detail, ['flow_m3_h','speed_fraction','throttled_kw','variable_kw','savings_gbp_year'], rows


def main():
    import sys
    import csv
    import matplotlib.pyplot as plt
    from matplotlib.widgets import Slider, Button
    from pathlib import Path

    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False,
                         'axes.spines.right': False, 'axes.titleweight': 'bold',
                         'legend.fontsize': 8, 'axes.edgecolor': '#a9b9bf',
                         'text.color': '#14354a', 'axes.labelcolor': '#14354a'})
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 8), facecolor='#f3f7fa')
    fig.subplots_adjust(left=.085, right=.965, top=.80, bottom=.365, wspace=.28)
    fig.text(.06, .93, TITLE, fontsize=21, weight='bold')
    fig.text(.96, .935, 'SIMULATED DATA', ha='right', fontsize=9)
    summary = fig.text(.06, .878, '', fontsize=14, weight='bold', color='#007369')
    detail = fig.text(.06, .84, '')
    status = fig.text(.06, .05, '', fontsize=9)
    sliders = {}
    for i, (key, label, low, high, default, step) in enumerate(PARAMS):
        ax = fig.add_axes([.18 + .47*(i%2), .24 - .06*(i//2), .23, .026])
        sliders[key] = Slider(ax, label, low, high, valinit=default,
                              valstep=step, color='#00867a')
    table = []

    def refresh(_=None):
        a.clear()
        b.clear()
        table.clear()
        status.set_text('')
        try:
            first, second, header, rows = calculate({k: v.val for k, v in sliders.items()}, a, b)
            table.extend([header, *rows])
            summary.set_text(first)
            detail.set_text(second)
            for axis in (a, b):
                axis.grid(alpha=.2)
        except ValueError as error:
            summary.set_text(str(error))
            detail.set_text('Adjust the inputs to return to a feasible design.')
        fig.canvas.draw_idle()

    def export(_):
        if not table:
            return
        path = Path(__file__).with_name('sensitivity.csv')
        try:
            with path.open('w', newline='') as output:
                csv.writer(output).writerows(table)
            status.set_text('Saved sensitivity.csv beside app.py')
        except OSError as exc:
            status.set_text(str(exc))
        fig.canvas.draw_idle()

    def reset(_):
        for slider in sliders.values():
            slider.reset()

    save = Button(fig.add_axes([.80, .033, .15, .05]), 'Export sweep CSV', color='#c3ebe5')
    restore = Button(fig.add_axes([.68, .033, .10, .05]), 'Reset')
    save.on_clicked(export)
    restore.on_clicked(reset)
    for slider in sliders.values():
        slider.on_changed(refresh)
    refresh()
    if '--preview' in sys.argv:
        export(None)
        status.set_text('')
        fig.savefig('preview.png', dpi=120)
    else:
        plt.show()


if __name__ == '__main__':
    main()
