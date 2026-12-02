process fastqc {
    tag "${fastq_files}"
    
    input:
        path fastq_files
    output:
        path "${task.process}/"
    
    """
    mkdir -p ${task.process}
    for fq in \${fastq_files}; do
        base=\$(basename \$fq)
        base_noext=\${base%%.*}
        fastqc -t 4 --outdir ${task.process}/${base_noext}_${task.process} \$fq
    done
    """
}
