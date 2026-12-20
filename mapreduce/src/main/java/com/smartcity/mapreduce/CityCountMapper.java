package com.smartcity.mapreduce;

import java.io.IOException;

import org.apache.hadoop.io.IntWritable;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Mapper;

/**
 * Mapper for "Total accidents per city".
 * Input: one line of the accidents.csv per call (including the header line,
 * which is skipped based on key==0).
 * Emits: (city, 1)
 */
public class CityCountMapper extends Mapper<LongWritable, Text, Text, IntWritable> {

    private static final IntWritable ONE = new IntWritable(1);
    private final Text cityKey = new Text();

    @Override
    protected void map(LongWritable key, Text value, Context context)
            throws IOException, InterruptedException {

        // Skip the CSV header row.
        if (key.get() == 0 && value.toString().startsWith("accident_id")) {
            return;
        }

        String line = value.toString();
        if (line.trim().isEmpty()) {
            return;
        }

        String[] fields = line.split(",", -1);
        // Column index 1 = city (see data/accidents.csv header)
        if (fields.length > 1) {
            String city = fields[1].trim();
            if (!city.isEmpty()) {
                cityKey.set(city);
                context.write(cityKey, ONE);
            }
        }
    }
}
