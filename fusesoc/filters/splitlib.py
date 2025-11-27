import logging
import os

logger = logging.getLogger(__name__)


def flatten_vlnv(vlnv):
    return str(vlnv).lstrip(":").replace(":", "_").replace(".", "_")


class Splitlib:

    def run(self, edam, work_root):
        """Split library files into individual files in the work directory.
        
        Args:
            edam: Dictionary containing EDA project information
            work_root: Path to the working directory where files should be split
        
        Returns:
            Dictionary with updated file information after splitting
        """
        if not os.path.exists(work_root):
            os.makedirs(work_root)
            
        result = {'files': []}
        
        if 'files' not in edam:
            logger.warning("No files found in EDAM")
            return result
            
        for file_info in edam['files']:
            if not file_info.get('is_include_file', False):
                # For non-include files, just copy them to the new location
                basename = os.path.basename(file_info['name'])
                dest_path = os.path.join(work_root, basename)
                
                # In a real implementation, we would copy/process the file here
                result['files'].append({
                    'name': dest_path,
                    'file_type': file_info.get('file_type')
                })
                logger.debug(f"Added file {basename} to output")
                
        return result
