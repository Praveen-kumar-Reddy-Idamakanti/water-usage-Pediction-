"""
Database Initialization Script
Creates database tables and initial data
"""

import sys
import os
import asyncio

# Add the backend directory to Python path
backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, backend_dir)

try:
    from app.database import init_db, drop_db
    from models.database.models import SessionLocal
    from services.model_service import model_service
    from utils.ai_integration import ai_integration
    IMPORTS_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Could not import modules: {e}")
    IMPORTS_AVAILABLE = False


async def create_database():
    """Create database tables"""
    if not IMPORTS_AVAILABLE:
        print("❌ Cannot create database - imports not available")
        return False
        
    print("Creating database tables...")
    try:
        init_db()
        print("✅ Database tables created successfully")
        return True
    except Exception as e:
        print(f"❌ Error creating database tables: {e}")
        return False


async def populate_models():
    """Populate models table with AI model information"""
    if not IMPORTS_AVAILABLE:
        print("❌ Cannot populate models - imports not available")
        return False
        
    print("Populating models table...")
    
    try:
        db = SessionLocal()
        
        # Get available models from AI integration
        available_models = await ai_integration.get_available_models()
        print(f"Found {len(available_models)} models: {available_models}")
        
        for model_name in available_models:
            try:
                # Get model metrics from AI integration
                ai_info = await ai_integration.get_model_metrics(model_name)
                
                # Prepare metrics for database
                metrics = {
                    "accuracy": ai_info.get("validation_metrics", {}).get("r2", 0.0),
                    "rmse": ai_info.get("validation_metrics", {}).get("rmse", 0.0),
                    "mae": ai_info.get("validation_metrics", {}).get("mae", 0.0),
                    "training_time_seconds": ai_info.get("training_time", 0),
                    "features_count": 51,  # Based on AI folder
                    "model_size_mb": 1.0,  # Estimated
                    "validation_metrics": ai_info.get("validation_metrics", {}),
                    "test_metrics": ai_info.get("test_metrics", {}),
                    "hyperparameters": {}  # Could be extracted if needed
                }
                
                # Save to database
                success = await model_service.save_model_metrics(model_name, metrics, db)
                if success:
                    print(f"✅ Saved model: {model_name}")
                else:
                    print(f"❌ Failed to save model: {model_name}")
                    
            except Exception as e:
                print(f"❌ Error processing model {model_name}: {e}")
        
        db.close()
        print("✅ Models table populated successfully")
        return True
        
    except Exception as e:
        print(f"❌ Error populating models table: {e}")
        return False


async def reset_database():
    """Reset database (drop and recreate)"""
    if not IMPORTS_AVAILABLE:
        print("❌ Cannot reset database - imports not available")
        return False
        
    print("Resetting database...")
    
    try:
        drop_db()
        print("✅ Old database tables dropped")
        
        if await create_database():
            if await populate_models():
                print("✅ Database reset completed successfully")
                return True
        
        return False
        
    except Exception as e:
        print(f"❌ Error resetting database: {e}")
        return False


async def main():
    """Main function"""
    print("🗄️ Water Usage Prediction Database Setup")
    print("=" * 50)
    
    if not IMPORTS_AVAILABLE:
        print("❌ Cannot proceed - required modules not available")
        print("Make sure you're running this from the backend directory")
        return
    
    # Check if database exists
    db_file = "./water_usage_predictions.db"
    if os.path.exists(db_file):
        print(f"⚠️  Database file already exists: {db_file}")
        try:
            choice = input("Do you want to reset the database? (y/n): ").lower().strip()
            
            if choice == 'y':
                await reset_database()
            else:
                print("Keeping existing database...")
                # Just ensure tables exist
                await create_database()
        except KeyboardInterrupt:
            print("\nOperation cancelled")
            return
    else:
        print("Creating new database...")
        await create_database()
        await populate_models()
    
    print("\n🎉 Database setup completed!")
    print(f"Database file: {os.path.abspath(db_file)}")


if __name__ == "__main__":
    asyncio.run(main())
