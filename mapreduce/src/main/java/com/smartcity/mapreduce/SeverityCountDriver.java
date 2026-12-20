package com.smartcity.mapreduce;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.IntWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;

/**
 * Driver for "Accident count by severity" MapReduce job.
 *
 * Run (after building the jar with `mvn package`):
 *
 *   hadoop jar smartcity-mapreduce.jar com.smartcity.mapreduce.SeverityCountDriver \
 *       /smartcity/accidents/accidents.csv /smartcity/output/severity_count
 */
public class SeverityCountDriver {

    public static void main(String[] args) throws Exception {
        if (args.length != 2) {
            System.err.println("Usage: SeverityCountDriver <input path> <output path>");
            System.exit(2);
        }

        Configuration conf = new Configuration();
        Job job = Job.getInstance(conf, "Smart City - Accident Count By Severity");
        job.setJarByClass(SeverityCountDriver.class);

        job.setMapperClass(SeverityCountMapper.class);
        job.setCombinerClass(SeverityCountReducer.class);
        job.setReducerClass(SeverityCountReducer.class);

        job.setOutputKeyClass(Text.class);
        job.setOutputValueClass(IntWritable.class);

        FileInputFormat.addInputPath(job, new Path(args[0]));
        FileOutputFormat.setOutputPath(job, new Path(args[1]));

        System.exit(job.waitForCompletion(true) ? 0 : 1);
    }
}
