"""Export one control node's force-displacement history from an Abaqus ODB."""
from __future__ import print_function
import argparse
import csv
import io
import os
import shutil
import subprocess
import sys
import tempfile


def column(field, label, region, frame):
    if field not in frame.fieldOutputs:
        raise ValueError("Frame %d is missing field output %s." % (frame.incrementNumber, field))
    output = frame.fieldOutputs[field]
    if label not in output.componentLabels:
        raise ValueError("Field %s has no component %s." % (field, label))
    values = output.getSubset(region=region).values
    if len(values) != 1:
        raise ValueError("%s requires exactly one nodal value in the monitor set; found %d."
                         % (field, len(values)))
    value = values[0]
    from abaqusConstants import DOUBLE_PRECISION
    data = value.dataDouble if value.precision == DOUBLE_PRECISION else value.data
    return float(data[output.componentLabels.index(label)])


def read_odb(path, step_name, region_name, direction):
    from odbAccess import openOdb
    odb = openOdb(path=path, readOnly=True)
    try:
        if step_name not in odb.steps:
            raise ValueError("Step %s not found. Available: %s." % (step_name, ', '.join(odb.steps.keys())))
        assembly = odb.rootAssembly
        node_sets = assembly.nodeSets
        if ':' in region_name:
            instance, region_name = region_name.split(':', 1)
            if instance not in assembly.instances:
                raise ValueError("Instance %s not found. Available: %s."
                                 % (instance, ', '.join(assembly.instances.keys())))
            node_sets = assembly.instances[instance].nodeSets
        if region_name not in node_sets:
            raise ValueError("Node set %s not found. Available: %s." % (region_name, ', '.join(node_sets.keys())))
        region = node_sets[region_name]
        rows = []
        for frame in odb.steps[step_name].frames:
            u2 = column('U', 'U2', region, frame)
            rf2 = column('RF', 'RF2', region, frame)
            rows.append((frame.incrementNumber, frame.frameValue, u2, rf2,
                         direction*u2, direction*rf2))
        if not rows:
            raise ValueError("The selected step has no saved frames.")
        return rows
    finally:
        odb.close()


def plot(prefix):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    with io.open(prefix + '.csv', encoding='ascii') as stream:
        rows = list(csv.DictReader(stream))
    plt.rcParams.update({'font.size': 11, 'axes.spines.top': False,
                         'axes.spines.right': False, 'pdf.fonttype': 42})
    fig, axis = plt.subplots(figsize=(5.6, 3.65), layout='constrained')
    axis.plot([float(r['travel_mm']) for r in rows],
              [float(r['force_N']) for r in rows], color='#154a65', lw=2.1)
    axis.set(xlabel='Tip travel (mm)', ylabel='Actuator force (N)')
    axis.grid(alpha=0.25)
    fig.savefig(prefix + '.png', dpi=360)
    fig.savefig(prefix + '.pdf')
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--odb', default='odb_cantilever.odb')
    parser.add_argument('--step', default='Bend')
    parser.add_argument('--region', default='LOAD_RP', help='Assembly set or INSTANCE:SET')
    parser.add_argument('--direction', type=int, choices=(-1, 1), default=-1,
                        help='Sign multiplier applied to U2 and RF2 for plotting')
    parser.add_argument('--output', default='force_displacement', help='Output path without extension')
    parser.add_argument('--abaqus', default='abaqus', help='Abaqus command on PATH')
    parser.add_argument('--read-only-stage', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args()
    if not os.path.isfile(args.odb):
        parser.error('ODB file does not exist: ' + args.odb)
    try:
        if args.read_only_stage:
            rows = read_odb(args.odb, args.step, args.region, args.direction)
            mode = 'wb' if sys.version_info[0] == 2 else 'w'
            with open(args.output + '.csv', mode) as stream:
                writer = csv.writer(stream, lineterminator='\n')
                writer.writerow(('increment', 'step_time_s', 'U2_mm', 'RF2_N', 'travel_mm', 'force_N'))
                writer.writerows(rows)
        else:
            with tempfile.TemporaryDirectory() as output:
                staged = os.path.join(output, 'force_displacement')
                launcher = shutil.which(args.abaqus)
                if launcher is None:
                    raise ValueError('Abaqus command not found: ' + args.abaqus)
                cmd = [launcher, 'python', os.path.abspath(__file__), '--read-only-stage',
                       '--odb', os.path.abspath(args.odb), '--step', args.step, '--region', args.region,
                       '--direction', str(args.direction), '--output', staged]
                subprocess.check_call(cmd)
                if not os.path.isfile(staged + '.csv'):
                    raise ValueError("Abaqus did not write the requested data. Check its output above.")
                plot(staged)
                for ext in ('.csv', '.png', '.pdf'):
                    shutil.copyfile(staged + ext, args.output + ext)
    except (ValueError, ImportError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(2, 'Export failed: %s\n' % error)


if __name__ == '__main__':
    main()
