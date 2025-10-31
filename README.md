# Tsui Lab Web Application

A Flask-based web application for managing crystal genome epitaxy deposition simulations.

## Features

- **Single Simulator**: Optimize crystal genome epitaxy deposition scheduling using parallel beam search
- **Multiple Simulation Types**: Support for various simulation algorithms (more coming soon)
- **Database Storage**: Save and retrieve simulation runs and results
- **Clean UI**: Modern, responsive interface for easy interaction

## Directory Structure

```
tsui-lab-web/
├── app.py                          # Main Flask application
├── config.py                       # Configuration settings
├── requirements.txt                # Python dependencies
├── README.md                       # This file
├── models/
│   └── epitaxy_scheduler.py       # Your EpitaxyScheduler class
├── database/
│   ├── db_manager.py               # Database manager
│   └── simulations.db              # SQLite database (created automatically)
├── static/
│   ├── css/
│   │   └── style.css               # Application styles
│   └── js/
│       └── main.js                 # JavaScript utilities
└── templates/
    ├── base.html                   # Base template
    ├── home.html                   # Home page
    └── deposition_simulator.html   # Simulator page
```

## Setup Instructions

### 1. Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### 2. Installation

1. **Clone or create the project directory:**
   ```bash
   mkdir tsui-lab-web
   cd tsui-lab-web
   ```

2. **Create the directory structure:**
   ```bash
   mkdir -p models database static/css static/js templates
   ```

3. **Add your EpitaxyScheduler class:**
   - Place your existing `EpitaxyScheduler` class in `models/epitaxy_scheduler.py`
   - Ensure it has the `find_optimal_assignment_parallel()` method

4. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv

   # On Windows:
   venv\Scripts\activate

   # On macOS/Linux:
   source venv/bin/activate
   ```

5. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### 3. Configuration

The application uses SQLite by default for database storage. Configuration can be modified in `config.py`.

**Environment Variables (optional):**
- `SECRET_KEY`: Secret key for Flask sessions (set in production)
- `FLASK_ENV`: Environment mode (development/production)
- `DATABASE_PATH`: Custom database file path

### 4. Running the Application

**Development mode:**
```bash
python app.py
```

The application will start on `http://localhost:5000`

**Production mode:**
```bash
export FLASK_ENV=production
export SECRET_KEY=your-secure-random-key
python app.py
```

Or use a production WSGI server like Gunicorn:
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### 5. Using the Application

1. **Home Page**: Navigate to `http://localhost:5000`
2. **Deposition Simulator**: Click "Get Started" or use the menu to access simulators
3. **Run a Simulation**:
   - Select simulation type from the left sidebar
   - Enter genome sequences (format: `ID: Element1-Element2-Element3`)
   - Configure parameters (pattern length, strips, beam width)
   - Check "Save results to database" if you want to store the run
   - Click "Simulate"

**Example Genome Input:**
```
G1: Mn-Co-Al-Co
G2: Fe-Ni-Cu
G3: Ti-Zr-Hf
```

## Database Schema

### Tables

**simulation_runs**
- `id`: Primary key
- `simulation_type`: Type of simulation (single, greedy-insertion, etc.)
- `input_data`: JSON string of input parameters
- `results`: JSON string of simulation results
- `timestamp`: When the simulation was run
- `notes`: Optional notes

**output_files**
- `id`: Primary key
- `run_id`: Foreign key to simulation_runs
- `filename`: Name of the output file
- `content`: File content (text/JSON)
- `file_type`: File type identifier

## Database Options

The current implementation uses **SQLite**, which is perfect for:
- Single-server deployments
- Small to medium data volumes
- Simple setup with no external dependencies

### Migration Options

If you need more features, you can migrate to:

**PostgreSQL** (Recommended for production):
- Better concurrency handling
- Advanced querying capabilities
- Suitable for multi-user environments
- Requires separate database server

**MongoDB**:
- Good for document-based storage
- Flexible schema
- Better for storing large JSON documents
- Requires separate database server

**To migrate to PostgreSQL:**
1. Install: `pip install psycopg2-binary flask-sqlalchemy`
2. Update `db_manager.py` to use SQLAlchemy
3. Set connection string in environment

## API Endpoints

- `GET /` - Home page
- `GET /deposition-simulator` - Simulator interface
- `POST /api/simulate/single` - Run single simulation
- `POST /api/simulate/greedy-insertion` - Greedy insertion (placeholder)
- `POST /api/simulate/brute-force` - Brute force (placeholder)
- `POST /api/simulate/greedy-cosine` - Greedy cosine (placeholder)
- `GET /api/history` - Get simulation history

## Customization

### Adding New Simulation Types

1. Add the simulator method to your `EpitaxyScheduler` class
2. Create a new route handler in `app.py`
3. Update the sidebar menu in `deposition_simulator.html`
4. Update the `updateSimulatorInfo()` function in the template

### Styling

Modify `static/css/style.css` to customize the appearance.

### Adding Features

- Add new routes in `app.py`
- Create new templates in `templates/`
- Extend `db_manager.py` for new data models

## Troubleshooting

**Database not found:**
- The database is created automatically on first run
- Check that the `database/` directory exists

**Import errors:**
- Ensure your `EpitaxyScheduler` class is properly placed in `models/epitaxy_scheduler.py`
- Check that all required dependencies are installed

**Port already in use:**
- Change the port in `app.py`: `app.run(port=5001)`

## Future Enhancements

- [ ] User authentication and authorization
- [ ] Real-time progress updates via WebSockets
- [ ] Export results to CSV/Excel
- [ ] Visualization of deposition sequences
- [ ] Comparison tool for multiple runs
- [ ] Batch simulation support
- [ ] API key authentication for programmatic access

## License

[Your License Here]

## Contact

Tsui Lab - [Contact Information]