import logging
import os
import subprocess

from yaml import dump, load

try:
    from yaml import CDumper as Dumper
    from yaml import CLoader as Loader
except ImportError:
    from yaml import Dumper, Loader

logger = logging.getLogger(__name__)


class Custom:
    def run(self, edam, work_root):
        """Run custom processing with EDAM data in the specified work directory
    
        Args:
            edam: Configuration data to process
            work_root: Working directory path for operations
        
        Returns:
            bool: True if operations completed successfully
        """
        try:
            # Ensure work directory exists
            os.makedirs(work_root, exist_ok=True)
        
            # Write EDAM data to YAML file
            edam_file = os.path.join(work_root, 'edam.yml')
            with open(edam_file, 'w') as f:
                dump(edam, f, Dumper=Dumper)
            
            # Example command execution
            cmd = ['echo', 'Processing EDAM data']
            subprocess.run(cmd, cwd=work_root, check=True)
        
            logger.info(f"Successfully processed EDAM data in {work_root}")
            return True
        
        except Exception as e:
            logger.error(f"Error in custom processing: {str(e)}")
            return False
