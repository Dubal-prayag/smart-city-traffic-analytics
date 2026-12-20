package com.smartcity.mapreduce;

import java.io.IOException;

import org.apache.hadoop.io.IntWritable;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Mapper;

/**
 * Mapper for "Accident count by severity".
 * Emits: (severity, 1)
 */
public class SeverityCountMapper extends Mapper<LongWritable, Text, Text, IntWritable> {

    private static final IntWritable ONE = new IntWritable(1);
    private final Text severityKey = new Text();

    @Override
    protected void map(LongWritable key, Text value, Context context)
            throws IOException, InterruptedException {

        if (key.get() == 0 && value.toString().startsWith("accident_id")) {
            return;
        }

        String line = value.toString();
        if (line.trim().isEmpty()) {
            return;
        }

        String[] fields = line.split(",", -1);
        // Column index 15 = severity (see data/accidents.csv header)
        if (fields.length > 15) {
            String severity = fields[15].trim();
            if (!severity.isEmpty()) {
                severityKey.set(severity);
                context.write(severityKey, ONE);
            }
        }
    }
}
