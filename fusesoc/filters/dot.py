import os


class Dot:
    def run(self, edam, work_root):
        """Generate a DOT graph file from EDAM data in the specified work directory
    
        Args:
            edam: Data structure containing graph information
            work_root: Directory where output file should be created
        
        Returns:
            Path to the generated DOT file
        """
        dot_path = os.path.join(work_root, "graph.dot")
    
        with open(dot_path, 'w') as f:
            f.write("digraph G {\n")
            f.write("  node [shape=box];\n")
        
            # Basic implementation - can be enhanced based on actual EDAM structure
            if hasattr(edam, 'nodes'):
                for node in edam.nodes:
                    f.write(f'  "{node.id}" [label="{node.label}"];\n')
        
            if hasattr(edam, 'edges'):
                for edge in edam.edges:
                    f.write(f'  "{edge.source}" -> "{edge.target}";\n')
        
            f.write("}\n")
    
        return dot_path
