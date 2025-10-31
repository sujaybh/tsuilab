from flask import Flask, render_template, request, jsonify, send_from_directory, abort
from datetime import datetime
import json
import traceback
import os
import mimetypes

# Ensure MIME types are set correctly
mimetypes.add_type('text/css', '.css')
mimetypes.add_type('application/javascript', '.js')

# Assuming these imports work based on your project structure
from models.epitaxy_scheduler import EpitaxyScheduler
from database.db_manager import DatabaseManager  # Your provided DatabaseManager class

# --- FLASK SETUP ---
app = Flask(__name__)
app.debug = True
app.config['SECRET_KEY'] = 'your-secret-key-here'  # Change in production

# Initialize database manager
db_manager = DatabaseManager()


# --- JINJA2 CUSTOM FILTERS for history.html ---
def to_comma_separated(value):
    """Formats a number with comma separators, or returns as is."""
    if isinstance(value, (int, float)):
        return f"{value:,}"
    return value


def count_genomes(genome_input_string):
    """Counts the number of genomes in the textarea input."""
    # Count lines that contain a colon (ID: Sequence)
    return len([line for line in genome_input_string.split('\n') if ':' in line])


# Register the custom filters
app.jinja_env.filters['to_comma_separated'] = to_comma_separated
app.jinja_env.filters['count_genomes'] = count_genomes


# --- UTILITY FUNCTION ---
def parse_genome_input(input_string):
    """
    Parse genome input string into dictionary.
    Expected format:
        G1: Mn-Co-Al-Co
        G2: Fe-Ni-Cu
    Or:
        {"G1": "Mn-Co-Al-Co", "G2": "Fe-Ni-Cu"}
    """
    genomes = {}

    # Try JSON format first
    try:
        genomes = json.loads(input_string)
        if isinstance(genomes, dict):
            return genomes
    except:
        pass

    # Parse line-by-line format
    lines = input_string.strip().split('\n')
    for line in lines:
        line = line.strip()
        if not line:
            continue

        if ':' in line:
            parts = line.split(':', 1)
            genome_id = parts[0].strip()
            sequence = parts[1].strip()
            genomes[genome_id] = sequence

    return genomes


# --- ROUTES ---

@app.route('/')
def home():
    """Home page - splash screen"""
    return render_template('home.html')


@app.route('/static/<path:filename>')
def serve_static(filename):
    """Explicitly serve static files with correct MIME types"""
    response = send_from_directory('static', filename)
    if filename.endswith('.css'):
        response.headers['Content-Type'] = 'text/css'
    elif filename.endswith('.js'):
        response.headers['Content-Type'] = 'application/javascript'
    return response


@app.route('/deposition-simulator')
def deposition_simulator():
    """Deposition simulator page"""
    return render_template('deposition_simulator.html')


# --- NEW HISTORY ROUTES ---
@app.route('/history', methods=['GET'])
def history_list():
    """Renders the list of recent simulation runs."""
    # Retrieve the latest 25 runs (adjust limit as needed)
    try:
        history = db_manager.get_run_history(limit=25)
        return render_template('history.html', history=history, run_id=None)
    except Exception as e:
        # Gracefully handle database errors on the history page
        return render_template('history.html', error=f"Could not load history: {str(e)}", run_id=None)


@app.route('/history/<int:run_id>', methods=['GET'])
def history_detail(run_id):
    """Renders the detailed view of a specific simulation run."""
    run = db_manager.get_run_by_id(run_id)
    if not run:
        abort(404)

    files = db_manager.get_output_files(run_id)

    # 'run' contains the run data, 'run_id' is passed to trigger the detail view in the template
    return render_template('history.html', run=run, run_id=run_id, files=files)


# --- API ROUTES (Unchanged, but kept for completeness) ---

@app.route('/api/simulate/single', methods=['POST'])
def simulate_single():
    """Handle single simulation requests"""
    try:
        data = request.json
        genome_input = data.get('genome_input', '')
        pattern_length = int(data.get('pattern_length', 5))
        num_strips = int(data.get('num_strips', 5))
        beam_width = int(data.get('beam_width', 3))
        save_results = data.get('save_results', False)

        # Parse genome input
        genomes = parse_genome_input(genome_input)

        if not genomes:
            return jsonify({
                'success': False,
                'error': 'Invalid genome input. Please enter genomes in format: ID1: Mn-Co-Al-Co'
            }), 400

        # Create scheduler and run simulation
        scheduler = EpitaxyScheduler(
            genomes=genomes,
            pattern_length=pattern_length,
            num_strips=num_strips,
            beam_width=beam_width
        )

        # Run the simulation - now returns a comprehensive dictionary
        result = scheduler.single_simulation()

        print(result)
        # Prepare response (limit operation_log for API response)
        response_data = {
            'success': result['success'],
            'results': {
                'best_assignment': result['best_assignment'],
                'min_moves': result['min_moves'],
                'execution_time': result['execution_time'],
                'statistics': result['statistics'],
                'efficiency_metrics': result['efficiency_metrics'],
                'genome_mapping': result['genome_mapping'],
                'operation_log': result['operation_log'][:100],  # Limit for API response
                'structured_moves': result['structured_moves'][:50]  # Limit for API response
            },
            'timestamp': result['timestamp']
        }

        # Save to database if requested
        if save_results:
            # Prepare input data for database
            input_data = {
                'genome_input': genome_input,  # Save the raw string input for better history display
                'pattern_length': pattern_length,
                'num_strips': num_strips,
                'beam_width': beam_width
            }

            # Prepare results for database (include everything)
            db_results = {
                'best_assignment': result['best_assignment'],
                'min_moves': result['min_moves'],
                'execution_time': result['execution_time'],
                'statistics': result['statistics'],
                'efficiency_metrics': result['efficiency_metrics'],
                'genome_mapping': result['genome_mapping'],
                'parameters': result['parameters'],
                'structured_moves': result['structured_moves'],  # Full structured moves
                'move_count': len(result['structured_moves'])
            }

            # Save simulation run
            run_id = db_manager.save_simulation_run(
                simulation_type='single',
                input_data=input_data,
                results=db_results,
                notes=f"Single simulation with {len(genomes)} genomes, {result['min_moves']} moves"
            )

            # Save the full operation log as a separate file
            db_manager.save_output_file(
                run_id=run_id,
                filename='operation_log.txt',
                content='\n'.join(result['operation_log']),
                file_type='log'
            )

            # Save structured moves as JSON
            db_manager.save_output_file(
                run_id=run_id,
                filename='structured_moves.json',
                content=json.dumps(result['structured_moves'], indent=2),
                file_type='json'
            )

            response_data['run_id'] = run_id
            response_data['saved'] = True

        return jsonify(response_data)

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500


@app.route('/api/simulate/greedy-insertion', methods=['POST'])
def simulate_greedy_insertion():
    """Placeholder for greedy insertion simulation"""
    return jsonify({
        'success': False,
        'error': 'Greedy Insertion Simulator not yet implemented'
    }), 501


@app.route('/api/simulate/brute-force', methods=['POST'])
def simulate_brute_force():
    """Placeholder for brute force simulation"""
    return jsonify({
        'success': False,
        'error': 'Brute Force Simulator not yet implemented'
    }), 501


@app.route('/api/simulate/greedy-cosine', methods=['POST'])
def simulate_greedy_cosine():
    """Placeholder for greedy cosine simulation"""
    return jsonify({
        'success': False,
        'error': 'Greedy Cosine Simulator not yet implemented'
    }), 501


@app.route('/api/history')
def get_history():
    """Get simulation run history (API endpoint, primarily for debugging/future use)"""
    try:
        limit = request.args.get('limit', 10, type=int)
        history = db_manager.get_run_history(limit=limit)
        return jsonify({
            'success': True,
            'history': history
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)