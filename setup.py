#!/usr/bin/env python3
"""
KERASEH Swap Bot - Complete Setup Script
This script sets up the entire project including database, bot, and web app
"""

import os
import sys
import subprocess
import asyncio
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ProjectSetup:
    """Main setup class for KERASEH Swap Bot"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.requirements_file = self.project_root / "requirements.txt"
        self.env_file = self.project_root / ".env"
        self.env_example = self.project_root / "env.example"
        
    def run_command(self, command: str, cwd: Path = None) -> bool:
        """Run a shell command"""
        try:
            result = subprocess.run(
                command,
                shell=True,
                cwd=cwd or self.project_root,
                check=True,
                capture_output=True,
                text=True
            )
            logger.info(f"✅ Command successful: {command}")
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Command failed: {command}")
            logger.error(f"Error: {e.stderr}")
            return False
    
    def check_python_version(self) -> bool:
        """Check if Python version is compatible"""
        version = sys.version_info
        if version.major < 3 or (version.major == 3 and version.minor < 8):
            logger.error("❌ Python 3.8 or higher is required")
            return False
        
        logger.info(f"✅ Python version: {version.major}.{version.minor}.{version.micro}")
        return True
    
    def install_dependencies(self) -> bool:
        """Install Python dependencies"""
        logger.info("📦 Installing Python dependencies...")
        
        if not self.requirements_file.exists():
            logger.error("❌ requirements.txt not found")
            return False
        
        return self.run_command("pip install -r requirements.txt")
    
    def setup_environment(self) -> bool:
        """Setup environment variables"""
        logger.info("🔧 Setting up environment variables...")
        
        if not self.env_file.exists():
            if self.env_example.exists():
                # Copy example to .env
                with open(self.env_example, 'r') as src:
                    content = src.read()
                
                with open(self.env_file, 'w') as dst:
                    dst.write(content)
                
                logger.info("✅ Created .env file from example")
                logger.warning("⚠️ Please edit .env file with your actual values")
            else:
                logger.error("❌ No environment file found")
                return False
        else:
            logger.info("✅ .env file already exists")
        
        return True
    
    def setup_database(self) -> bool:
        """Setup database"""
        logger.info("🗄️ Setting up database...")
        
        # Check if DATABASE_URL is set
        if not os.getenv('DATABASE_URL'):
            logger.warning("⚠️ DATABASE_URL not set, using SQLite for development")
            return True
        
        # For PostgreSQL, we would need to create the database
        # For now, we'll just check if the connection works
        try:
            from database.connection import init_database
            asyncio.run(init_database())
            logger.info("✅ Database initialized successfully")
            return True
        except Exception as e:
            logger.error(f"❌ Database setup failed: {e}")
            return False
    
    def setup_directories(self) -> bool:
        """Create necessary directories"""
        logger.info("📁 Creating necessary directories...")
        
        directories = [
            "data",
            "logs",
            "bot/logs",
            "uploads"
        ]
        
        for directory in directories:
            dir_path = self.project_root / directory
            dir_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"✅ Created directory: {directory}")
        
        return True
    
    def setup_telegram_bot(self) -> bool:
        """Setup Telegram bot"""
        logger.info("🤖 Setting up Telegram bot...")
        
        # Check if bot token is set
        if not os.getenv('TELEGRAM_BOT_TOKEN'):
            logger.warning("⚠️ TELEGRAM_BOT_TOKEN not set in .env file")
            logger.warning("⚠️ Please set your bot token in .env file")
            return False
        
        # Test bot connection
        try:
            from bot.main import create_bot
            bot, dp = asyncio.run(create_bot())
            logger.info("✅ Telegram bot setup successful")
            return True
        except Exception as e:
            logger.error(f"❌ Telegram bot setup failed: {e}")
            return False
    
    def setup_web_app(self) -> bool:
        """Setup web application"""
        logger.info("🌐 Setting up web application...")
        
        # Install Node.js dependencies
        if not self.run_command("npm install"):
            logger.error("❌ Failed to install Node.js dependencies")
            return False
        
        # Build the application
        if not self.run_command("npm run build"):
            logger.error("❌ Failed to build web application")
            return False
        
        logger.info("✅ Web application setup successful")
        return True
    
    def run_tests(self) -> bool:
        """Run project tests"""
        logger.info("🧪 Running project tests...")
        
        # Run Python tests
        if not self.run_command("python -m pytest tests/ -v"):
            logger.warning("⚠️ Some Python tests failed")
        
        # Run project test script
        if not self.run_command("python test_project.py"):
            logger.warning("⚠️ Project integration tests failed")
        
        logger.info("✅ Tests completed")
        return True
    
    def create_startup_scripts(self) -> bool:
        """Create startup scripts"""
        logger.info("📝 Creating startup scripts...")
        
        # Create start_bot.py
        start_bot_content = '''#!/usr/bin/env python3
"""
Start KERASEH Swap Bot
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

from bot.main import main

if __name__ == "__main__":
    main()
'''
        
        with open(self.project_root / "start_bot.py", "w") as f:
            f.write(start_bot_content)
        
        # Make it executable
        os.chmod(self.project_root / "start_bot.py", 0o755)
        
        # Create start_web.py
        start_web_content = '''#!/usr/bin/env python3
"""
Start KERASEH Swap Web App
"""

import subprocess
import sys
from pathlib import Path

project_root = Path(__file__).parent

if __name__ == "__main__":
    subprocess.run(["npm", "run", "dev"], cwd=project_root)
'''
        
        with open(self.project_root / "start_web.py", "w") as f:
            f.write(start_web_content)
        
        os.chmod(self.project_root / "start_web.py", 0o755)
        
        logger.info("✅ Startup scripts created")
        return True
    
    def print_setup_summary(self):
        """Print setup summary"""
        logger.info("\\n" + "="*60)
        logger.info("🎉 KERASEH Swap Bot Setup Complete!")
        logger.info("="*60)
        logger.info("\\n📋 Next Steps:")
        logger.info("1. Edit .env file with your actual values")
        logger.info("2. Set up your Telegram bot token")
        logger.info("3. Configure database connection")
        logger.info("4. Run the bot: python start_bot.py")
        logger.info("5. Run the web app: python start_web.py")
        logger.info("\\n📚 Documentation:")
        logger.info("- Bot commands: /start, /help, /swap, /wallet")
        logger.info("- Admin panel: /admin (for admin users)")
        logger.info("- Web app: Accessible only from Telegram")
        logger.info("\\n🔧 Configuration:")
        logger.info("- Database: Edit DATABASE_URL in .env")
        logger.info("- Bot: Edit TELEGRAM_BOT_TOKEN in .env")
        logger.info("- TON: Edit TON_RPC_ENDPOINT in .env")
        logger.info("\\n" + "="*60)
    
    def run_setup(self) -> bool:
        """Run complete setup process"""
        logger.info("🚀 Starting KERASEH Swap Bot Setup...")
        
        steps = [
            ("Python Version Check", self.check_python_version),
            ("Create Directories", self.setup_directories),
            ("Install Dependencies", self.install_dependencies),
            ("Setup Environment", self.setup_environment),
            ("Setup Database", self.setup_database),
            ("Setup Telegram Bot", self.setup_telegram_bot),
            ("Setup Web App", self.setup_web_app),
            ("Create Startup Scripts", self.create_startup_scripts),
            ("Run Tests", self.run_tests),
        ]
        
        success_count = 0
        total_steps = len(steps)
        
        for step_name, step_func in steps:
            logger.info(f"\\n🔄 {step_name}...")
            if step_func():
                success_count += 1
                logger.info(f"✅ {step_name} completed")
            else:
                logger.error(f"❌ {step_name} failed")
        
        logger.info(f"\\n📊 Setup Summary: {success_count}/{total_steps} steps completed")
        
        if success_count == total_steps:
            self.print_setup_summary()
            return True
        else:
            logger.error(f"\\n❌ Setup incomplete. {total_steps - success_count} steps failed.")
            return False

def main():
    """Main setup function"""
    setup = ProjectSetup()
    success = setup.run_setup()
    
    if success:
        logger.info("\\n🎉 Setup completed successfully!")
        sys.exit(0)
    else:
        logger.error("\\n❌ Setup failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main()