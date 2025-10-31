import os


class Config:
    """Base configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'

    # Database configuration
    DATABASE_PATH = os.environ.get('DATABASE_PATH') or 'database/simulations.db'

    # Simulation defaults
    DEFAULT_PATTERN_LENGTH = 5
    DEFAULT_NUM_STRIPS = 5
    DEFAULT_BEAM_WIDTH = 3

    # File storage
    OUTPUT_FILES_DIR = 'output_files'
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

    # API rate limiting (if needed in future)
    RATELIMIT_ENABLED = False
    RATELIMIT_DEFAULT = "100 per hour"


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    SECRET_KEY = os.environ.get('SECRET_KEY')

    if not SECRET_KEY:
        raise ValueError("SECRET_KEY environment variable must be set in production")


class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True
    DATABASE_PATH = ':memory:'  # Use in-memory database for tests


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}


def get_config(env=None):
    """Get configuration based on environment"""
    if env is None:
        env = os.environ.get('FLASK_ENV', 'development')
    return config.get(env, config['default'])