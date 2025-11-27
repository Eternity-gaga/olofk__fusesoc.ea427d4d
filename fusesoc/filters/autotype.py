import logging
import os

logger = logging.getLogger(__name__)


class Autotype:

    def run(self, edam, work_root):
        """TODO: Implement this function"""
        if not os.path.exists(work_root):
            logger.error(f"Work root directory does not exist: {work_root}")
            return False
        
        if not isinstance(edam, dict):
            logger.error("EDAM data must be a dictionary")
            return False
            
        logger.info(f"Starting autotype processing in {work_root}")
        
        try:
            for filename, content in edam.items():
                filepath = os.path.join(work_root, filename)
                with open(filepath, 'w') as f:
                    f.write(str(content))
                logger.debug(f"Created/updated file: {filepath}")
            
            logger.info("Autotype processing completed successfully")
            return True
        except Exception as e:
            logger.error(f"Error during autotype processing: {str(e)}")
            return False
