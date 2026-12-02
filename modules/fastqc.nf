process fastqc {
    tag "$fastq_file"

    input:
    tuple val(prefix), path(fastq_file)

    output:
    path "${prefix}_*_fastqc.html"
    path "${prefix}_*_fastqc.zip"

    script:
    """
    fastqc --threads 4 --outdir .
    mv *_fastqc.html "${prefix}_$(basename "$fastq_file")_fastqc.html"
    mv *_fastqc.zip  "${prefix}_$(basename "$fastq_file")_fastqc.zip"
    """
}
