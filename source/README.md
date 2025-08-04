# Statewide LiDAR Surface Elements

## Description


``` 
    """
    Extracts breaklines from a LAZ file based on elevation gradient.
    (method) def extract_breaklines(self: Self@Surface_Manager, laz_file: Any, threshold: float = 0.5) -> list

    :param laz_file: Path to the input LAZ file.
    :param threshold: Gradient threshold for detecting breaklines.
    :return: List of breaklines, each as a list of (x, y, z) tuples.
    """
```



## Parameters
    ### laz_file
    Path to the input laz file

    ### threshold
    Gradient threshold for detecting breaklines

## Returns
    ### out
    List of breaklines, each as a list of (x, y, z) tuples.

that takes a LAZ file path and a gradient threshold as input, and returns a list of 3D breaklines extracted from the file based on elevation gradient.

## Here's a succinct breakdown:

**1.** Reads a LAZ file using laspy.

**2.** Filters out ground points (classification 2).

**3.** Builds a Delaunay triangulation from the ground points.

**4.** Calculates elevation gradients for each edge in the triangulation.

**5.** Filters edges with high gradients (> threshold) and length > 1 as breaklines.

**6.** Formats breaklines as lists of 3D points.

**7.** Returns the list of breaklines.

The method is designed to extract breaklines from LiDAR data, which are lines that represent significant changes in elevation. The threshold parameter controls the sensitivity of the breakline detection. 


def read_every_nth_point(self, las_file_path, n):