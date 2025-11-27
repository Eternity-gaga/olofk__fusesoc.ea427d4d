import logging
import os

logger = logging.getLogger(__name__)


def flatten_vlnv(vlnv):
    return str(vlnv).lstrip(":").replace(":", "_").replace(".", "_")


class Splitlib:
    def run(self, edam, work_root):
        """Split library files based on VLNV identifiers
    
        Args:
            edam: EDA Metadata containing library information
            work_root: Working directory for output files
        
        Returns:
            None
        """
        if not os.path.exists(work_root):
            os.makedirs(work_root)
    
        if 'libraries' not in edam:
            logger.warning("No libraries found in EDAM")
            return
    
        for lib in edam['libraries']:
            if 'name' not in lib:
                continue
            
            flat_name = flatten_vlnv(lib['name'])
            lib_dir = os.path.join(work_root, flat_name)
            os.makedirs(lib_dir, exist_ok=True)
        
            # Process library files if they exist
            if 'files' in lib:
                for file in lib['files']:
                    if not os.path.exists(file):
                        logger.warning(f"File not found: {file}")
                        continue
                
                    # Copy or process files here
                    dest = os.path.join(lib_dir, os.path.basename(file))
                    try:
                        with open(file, 'rb') as src_file, open(dest, 'wb') as dst_file:
                            dst_file.write(src_file.read())
                        logger.info(f"Copied {file} to {dest}")
                    except IOError as e:
                        logger.error(f"Failed to copy {file}: {str(e)}")
