def get_build_status(project_name:str)-> str:
    """
    returns the status of a project basedon the content of the build_data dict.

    :param project_name: A string of the name of the project you are looking up written in snake case.
    :return: A string with the project status or unknown if the project name is notinthe dict.
    """
    build_data={"patch_loop":"failed","spec_builder":"passed","review_graph":"pending"}

    return build_data.get(project_name, "unknown")