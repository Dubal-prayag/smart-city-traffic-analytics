package com.smartcity.mapreduce;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.IntWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;

/**
 * Driver for "Total accidents per city" MapReduce job.
 *
 * Run (from inside the resourcemanager/namenode container, after building
 * the jar with `mvn package`):
 *
 *   hadoop jar smartcity-mapreduce.jar com.smartcity.mapreduce.CityCountDriver \
 *       /smartcity/accidents/accidents.csv /smartcity/output/city_count
 */
public class CityCountDriver {

    public static void main(String[] args) throws Exception {
        if (args.length != 2) {
            System.err.println("Usage: CityCountDriver <input path> <output path>");
            System.exit(2);
        }

        Configuration conf = new Configuration();
        Job job = Job.getInstance(conf, "Smart City - Accident Count By City");
        job.setJarByClass(CityCountDriver.class);

        job.setMapperClass(CityCountMapper.class);
        job.setCombinerClass(CityCountReducer.class);
        job.setReducerClass(CityCountReducer.class);

        job.setOutputKeyClass(Text.class);
        job.setOutputValueClass(IntWritable.class);

        FileInputFormat.addInputPath(job, new Path(args[0]));
        FileOutputFormat.setOutputPath(job, new Path(args[1]));

        System.exit(job.waitForCompletion(true) ? 0 : 1);
    }
}
