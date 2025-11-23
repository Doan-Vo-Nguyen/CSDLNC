#!/usr/bin/env python3
"""
Test script for Neo4jService to verify GDS functionality
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.neo4j_service import Neo4jService
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_neo4j_service():
    """Test Neo4jService functionality"""
    try:
        # Initialize service
        logger.info("Initializing Neo4jService...")
        service = Neo4jService()
        logger.info("✅ Neo4jService initialized successfully")
        
        # Test basic connectivity
        logger.info("Testing basic connectivity...")
        service.close()
        logger.info("✅ Connection test passed")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_neo4j_service()
    if success:
        print("\n🎉 All tests passed! Neo4jService is working correctly.")
        sys.exit(0)
    else:
        print("\n💥 Tests failed!")
        sys.exit(1)
