process fastqc {
    tag "$fastq_file"

    input:
    tuple val(prefix), path(fastq_file)

    output:
    path "${prefix}_*_fastqc.html"
    path "${prefix}_*_fastqc.zip"

    script:
    """
    fastqc --threads 4 --outdir . $fastq_file

    base=\$(basename "$fastq_file" .fastq.gz)

    mv "\${base}_fastqc.html" "${prefix}_\${base}_fastqc.html"
    mv "\${base}_fastqc.zip"  "${prefix}_\${base}_fastqc.zip"
    """
}
