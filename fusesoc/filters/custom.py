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
        """Run custom commands based on EDAM configuration in specified work directory
        
        Args:
            edam: Dictionary containing configuration (likely loaded from YAML)
            work_root: Working directory path where commands should be executed
            
        Returns:
            Dictionary containing results or status of the operations
            
        Raises:
            subprocess.CalledProcessError: If any command fails
            OSError: If working directory doesn't exist
        """
        if not os.path.exists(work_root):
            raise OSError(f"Working directory {work_root} does not exist")
            
        if not isinstance(edam, dict):
            edam = load(edam, Loader=Loader)
            
        original_dir = os.getcwd()
        os.chdir(work_root)
        
        try:
            results = {}
            
            if 'commands' in edam:
                for name, cmd in edam['commands'].items():
                    logger.info(f"Running command: {cmd}")
                    try:
                        output = subprocess.check_output(
                            cmd, shell=True, stderr=subprocess.STDOUT
                        )
                        results[name] = {
                            'status': 'success',
                            'output': output.decode('utf-8')
                        }
                    except subprocess.CalledProcessError as e:
                        results[name] = {
                            'status': 'failed',
                            'output': e.output.decode('utf-8'),
                            'returncode': e.returncode
                        }
                        raise
                        
            if 'yaml_output' in edam:
                with open(edam['yaml_output'], 'w') as f:
                    dump(results, f, Dumper=Dumper)
                    
            return results
            
        finally:
            os.chdir(original_dir)
